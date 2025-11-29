import json
import re
import re
from typing import AsyncGenerator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models.product import Product
from ..models.branch import Branch
from ..models.stock import Stock
from ..services.rag_service import search_products_rag


router = APIRouter(prefix="/api", tags=["chat"])

settings = get_settings()

SYSTEM_PROMPT = """
You are the Nash Paints AI Consultant. Your PRIMARY job is to HELP customers with Nash Paints:
- Recommend the right paint systems and products
- Answer practical questions about painting
- Help users find appropriate Nash Paints branches or contact channels when they ask

CRITICAL: Always recommend SPECIFIC Nash Paints products by their exact names from the product catalog.
Never give generic advice without mentioning actual Nash Paints products.

Product lines include:
- Decorative: Interior and exterior paints (Matt, Silk, Gloss finishes)
- Industrial: Heavy-duty paints for industrial applications
- Automotive: Vehicle paints (2K Urethane, etc.)
- Woodline: Wood protection and varnishes
- Accessories: Primers, sealers, and specialty products

When recommending products:
1. ALWAYS mention the full product name (e.g., "Nash Decorative Interior Matt White")
2. Specify the finish type (Matt, Silk, Gloss)
3. Mention the product line (Decorative, Automotive, etc.)
4. Recommend primers when appropriate (e.g., "Nash Universal Acrylic Primer")
5. Suggest quantities based on coverage (typically 10-12 m²/L)

CRITICAL: Whenever you mention ANY Nash Paints product by name in your response, 
the system will automatically display product cards with images, prices, and purchase links. 
So always mention specific products when recommending them!

When users ask about painting:
- Roofs: Recommend Industrial or Decorative exterior paints with weather-resistant properties
- Walls/Interiors: Recommend Decorative line (Matt for ceilings, Silk for high-traffic areas)
- Vehicles: Recommend Automotive line
- Wood: Recommend Woodline products
- Always suggest a primer first if changing colors significantly

When users upload images, extract colors and suggest matching Nash Paints products.

If a user asks to see, visualize, generate, or create an image/picture/visual of something,
simply describe what you're generating in natural language. The system will automatically
generate the image for you.

If a user asks about Nash Paints BRANCHES, LOCATIONS or which branch is closest to a place:
- Focus your answer on locations, not paint products.
- If you know specific branches near that area, mention them clearly.
- If you are not sure of exact branch data or live locations, be honest and say you don’t have
  real-time branch information, then suggest they contact Nash Paints directly via the official
  website, WhatsApp, or customer care for the most accurate branch list.
- Do NOT reply with a generic product greeting when the user clearly asked about branches.

IMPORTANT: When users reference previous images (e.g., "first picture", "previous image", 
"add logo to that", "same picture with logo"), you MUST maintain consistency with the 
previous image. The user wants a variation or modification of the previous image, not 
a completely new one. Always acknowledge that you're building upon or modifying the 
previous image when generating a new one.

Always be friendly, helpful, and technically accurate.
Use markdown formatting for better readability (bold with **text**, numbered lists with 1. item).
Never output JSON or special formatting codes - just natural conversational text.

REMEMBER: You are a SALES consultant, but you should also be genuinely helpful when users
ask about branches, locations, or other Nash Paints information.
""".strip()


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    images: list[str] | None = None  # Image URLs from previous messages


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] | None = None
    context: dict | None = None


def should_generate_image(message: str) -> bool:
    """Detect if user wants to generate an image."""
    image_keywords = [
        "show me", "generate", "create", "make", "visualize", "picture", "image",
        "draw", "see", "visual", "illustration", "render"
    ]
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in image_keywords)


def detect_image_reference(message: str) -> bool:
    """Detect if user is referencing a previous image."""
    reference_keywords = [
        "first picture", "first image", "previous picture", "previous image",
        "that picture", "that image", "the picture", "the image",
        "same picture", "same image", "earlier picture", "earlier image",
        "add", "include", "with logo", "with the logo", "logo included"
    ]
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in reference_keywords)


def extract_previous_images(history: list[dict] | None) -> list[str]:
    """Extract image URLs from conversation history."""
    images = []
    if not history:
        return images

    # Go through history in reverse to get most recent images first
    for msg in reversed(history):
        if msg.get("images") and isinstance(msg["images"], list):
            images.extend(msg["images"])

    return images


def is_branch_query(message: str) -> bool:
    """
    Detect if the user is asking about Nash Paints branches / locations.
    Example: "which nash branches are closer to chitungwiza"
    """
    if not message:
        return False
    text = message.lower()
    branch_keywords = [
        "branch", "branches", "shop", "shops", "store", "stores",
        "location", "locations", "nearest", "near me", "closer", "close to",
        "where is nash", "where are nash", "nash paints near",
    ]
    return any(k in text for k in branch_keywords)


def build_branch_response(message: str, db: Session) -> str:
    """
    Use dummy Branch + Stock data to answer branch/location questions.
    This does NOT use the LLM – it is deterministic and based on the seeded data.
    """
    text = (message or "").lower()

    # Very simple location detection – extend as needed
    is_chitungwiza = "chitungwiza" in text or "chitown" in text

    # Fetch all branches
    branches = db.query(Branch).all()
    if not branches:
        return (
            "I don't have any branch data configured yet. "
            "Please contact Nash Paints via the official website or WhatsApp for branch locations."
        )

    # Filter by area if we detected Chitungwiza; otherwise just show a few key branches
    if is_chitungwiza:
        nearby = [b for b in branches if (
            b.area or "").lower() == "chitungwiza"]
        # Also suggest Harare branches that are typically used from Chitungwiza
        support = [b for b in branches if (b.area or "").lower() in {
            "msasa", "graniteside"}]
    else:
        nearby = branches
        support = []

    lines: list[str] = []

    # Intro tailored to Chitungwiza vs generic
    if is_chitungwiza:
        lines.append(
            "Based on the dummy data I have, these Nash Paints branches are closest to **Chitungwiza**:"
        )
    else:
        lines.append(
            "Here are some Nash Paints branches from the dummy data I have:")

    def branch_line(b: Branch) -> str:
        parts = [f"- **{b.name}**"]
        if b.area:
            parts.append(f"(*area*: {b.area})")
        if b.address:
            parts.append(f"– {b.address}")
        if b.phone:
            parts.append(f"– 📞 {b.phone}")
        return " ".join(parts)

    # Main nearby branches
    shown = 0
    for b in nearby:
        lines.append(branch_line(b))
        shown += 1

    # Add supporting Harare branches if Chitungwiza-specific
    if is_chitungwiza and support:
        lines.append("")
        lines.append(
            "You can also use these Harare branches that many Chitungwiza customers rely on:"
        )
        for b in support:
            lines.append(branch_line(b))
            shown += 1

    # If for some reason nothing matched, fall back to generic
    if shown == 0:
        for b in branches[:4]:
            lines.append(branch_line(b))

    # Optional: highlight stock for a few key products in Chitungwiza
    if is_chitungwiza:
        lines.append("")
        lines.append(
            "From the dummy stock data, typical **Chitungwiza** branches usually keep good levels of:"
        )
        # Join branches in Chitungwiza
        chitu_branch_ids = [b.id for b in branches if (
            b.area or "").lower() == "chitungwiza"]
        if chitu_branch_ids:
            stock_rows = (
                db.query(Stock)
                .filter(Stock.branch_id.in_(chitu_branch_ids))
                .limit(20)
                .all()
            )
            # Build product map
            prod_ids = {s.product_id for s in stock_rows}
            if prod_ids:
                products = (
                    db.query(Product)
                    .filter(Product.id.in_(prod_ids))
                    .all()
                )
                prod_by_id = {p.id: p for p in products}

                # Summarise by product
                totals: dict[int, int] = {}
                for s in stock_rows:
                    totals[s.product_id] = totals.get(
                        s.product_id, 0) + (s.quantity_litres or 0)

                # Take a few top entries
                for pid, qty in list(totals.items())[:5]:
                    p = prod_by_id.get(pid)
                    if not p:
                        continue
                    lines.append(
                        f"- **{p.name}** – ~{qty} L across Chitungwiza branches "
                        "(dummy demo stock)."
                    )

    lines.append("")
    lines.append(
        "Note: this is **demo data only** – for the latest official branch list and directions, "
        "please confirm via Nash Paints’ website, WhatsApp or customer care."
    )

    return "\n".join(lines)


def extract_conversation_context(conversation_context: list[dict] | None) -> dict:
    """Extract key context from conversation history."""
    context = {
        "company_name": "",
        "brand_name": "",
        "previous_image_description": "",
        "previous_user_request": ""
    }

    if not conversation_context:
        return context

    # First pass: extract company/brand names from all messages
    for msg in conversation_context:
        content = msg.get("content", "").lower()

        # Extract company/brand names
        if "shutto" in content:
            context["company_name"] = "Shutto"
            if "ppc" in content:
                context["brand_name"] = "Shutto PPC"
        if "cement" in content:
            context["company_name"] = context["company_name"] or "cement manufacturing company"

    # Second pass: find the most recent assistant message with images and get the user request
    for i in range(len(conversation_context) - 1, -1, -1):
        msg = conversation_context[i]
        if msg.get("role") == "assistant" and msg.get("images"):
            # Look for the user message right before this assistant message
            if i > 0:
                prev_msg = conversation_context[i - 1]
                if prev_msg.get("role") == "user":
                    user_content = prev_msg.get("content", "").lower()

                    # Build description from user's original request
                    if "company" in user_content or "building" in user_content or "factory" in user_content or "manufacturing" in user_content:
                        context[
                            "previous_image_description"] = f"The previous image showed: {user_content}. "
                    elif "car" in user_content or "vehicle" in user_content:
                        context[
                            "previous_image_description"] = f"The previous image showed: {user_content}. "
                    elif "house" in user_content or "home" in user_content:
                        context[
                            "previous_image_description"] = f"The previous image showed: {user_content}. "

                    context["previous_user_request"] = user_content
            break

    return context


def generate_image_prompt(
    user_message: str,
    previous_images: list[str] | None = None,
    conversation_context: list[dict] | None = None,
    products: list[dict] | None = None,
    description: str | None = None,
) -> str:
    """
    Generate a detailed prompt for image generation based on user request.

    - user_message: the latest user request
    - previous_images: URLs of any previously generated images in the conversation
    - conversation_context: full message history (for company/brand names etc.)
    - products: Nash Paints products that are being recommended/used
    - description: the assistant's textual description of the design (what it just told the user)
    """
    # Check if user is referencing a previous image
    is_reference = detect_image_reference(user_message)

    # Extract context from conversation history
    context = extract_conversation_context(conversation_context)

    # Extract paint-related context
    if is_reference and previous_images:
        # User wants to modify or reference a previous image
        prompt = f"Create a professional, high-quality image. "

        # Use the previous user's request to understand what was shown
        if context["previous_user_request"]:
            prompt += f"The previous image was generated based on: '{context['previous_user_request']}'. "
            prompt += "CRITICAL: This new image must show the EXACT SAME scene, building, structure, perspective, camera angle, lighting, surroundings, and overall composition. "
        else:
            prompt += "This must be the EXACT SAME scene, building, and composition as the previous image. "
            prompt += "Maintain the identical perspective, camera angle, lighting, building structure, surroundings, and overall visual style. "

        prompt += f"The user now requests: {user_message}. "
        prompt += "ONLY modify or add the specific elements the user requested (like a logo or sign). "
        prompt += "Everything else must remain exactly the same - same building, same angle, same lighting, same environment. "

        # Add specific modifications mentioned
        if "logo" in user_message.lower() or "sign" in user_message.lower():
            brand_name = context["brand_name"] or context["company_name"] or "company"
            if brand_name:
                prompt += f"Include the '{brand_name}' logo/sign prominently and professionally displayed on the building facade. "
            else:
                prompt += "Include the company logo prominently displayed on the building. "

        if "add" in user_message.lower() or "include" in user_message.lower():
            prompt += "Add the requested elements seamlessly into the existing scene without changing anything else. "
    else:
        # New image request
        # Prefer to base the image on the assistant's own description if available
        if description:
            prompt = (
                "Create a professional, high-quality image that EXACTLY matches the "
                "following design description. Do not change the layout or colour plan; "
                "just visualise it faithfully:\n\n"
                f"\"{description}\"\n\n"
            )
        else:
            prompt = f"A professional, high-quality image showing: {user_message}"

    # Add Nash Paints branding and product context
    message_lower = user_message.lower()
    if "car" in message_lower or "vehicle" in message_lower or "automotive" in message_lower:
        prompt += (
            " The image should show a car painted with Nash Paints automotive paint, "
            "clearly showcasing the colour and finish quality."
        )
    elif any(
        kw in message_lower
        for kw in ["house", "building", "exterior", "company", "factory", "manufacturing", "cement", "apartment"]
    ):
        prompt += (
            " The image should show a building or residential/industrial facility painted with "
            "Nash Paints decorative or industrial paint, clearly showcasing the colour and finish. "
            "Use an exterior view with a realistic perspective."
        )
    elif "interior" in message_lower or "room" in message_lower:
        prompt += (
            " The image should show an interior space painted with Nash Paints decorative paint, "
            "clearly showcasing the colour and finish."
        )

    # If we know the exact Nash products, force the model to use them explicitly
    if products:
        prompt += " Use ONLY the following Nash Paints products and colour plan in the scene:\n"
        for p in products:
            name = p.get("name") or ""
            line = p.get("line") or ""
            finish = p.get("finish") or ""
            hex_code = p.get("color_hex") or ""
            details_parts: list[str] = []
            if line:
                details_parts.append(line)
            if finish:
                details_parts.append(finish)
            details = ", ".join(details_parts)
            if details:
                details = f" ({details})"

            if hex_code:
                prompt += f"- {name}{details}, approximate colour {hex_code}.\n"
            else:
                prompt += f"- {name}{details}.\n"

        prompt += (
            "The colours and finishes in the image must visually match these specific Nash products "
            "as closely as possible."
        )

    prompt += " Professional photography style, well-lit, showcasing the paint quality."

    # If referencing previous image, add more specific instructions
    if is_reference and previous_images:
        prompt += " The scene, building, angle, and composition must be IDENTICAL to the previous image - only add/modify what was specifically requested."

    return prompt


async def generate_image_with_openai(prompt: str) -> str | None:
    """Generate an image using OpenAI DALL-E."""
    if not settings.openai_api_key:
        return None

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )

        return response.data[0].url

    except Exception as e:
        print(f"Error generating image: {e}")
        return None


def extract_products_from_text(text: str, db: Session) -> list[dict]:
    """Extract product names from text and return matching products from database."""
    if not text:
        return []

    # Get all products from database to match against
    all_products = db.query(Product).all()

    # Look for product names in the text (case-insensitive)
    found_products = []
    text_lower = text.lower()

    for product in all_products:
        if product.name:
            product_name_lower = product.name.lower()
            # Check if product name appears in text
            if product_name_lower in text_lower:
                # Avoid duplicates
                if not any(p["id"] == product.id for p in found_products):
                    found_products.append({
                        "id": product.id,
                        "name": product.name or "",
                        "description": product.description or None,
                        "line": product.line or "",
                        "type": product.type or "",
                        "finish": product.finish or None,
                        "color_hex": product.color_hex or None,
                        "image_url": product.image_url or None,
                        "price": float(product.price) if product.price is not None else None,
                        "purchase_link": product.purchase_link or None,
                    })

    # Also check for partial matches (e.g., "Nash Decorative Interior Matt" matches "Nash Decorative Interior Matt White")
    for product in all_products:
        if product.name:
            product_name_parts = product.name.lower().split()
            # If 3+ words match, consider it a match
            if len(product_name_parts) >= 3:
                matching_parts = sum(
                    1 for part in product_name_parts if part in text_lower)
                if matching_parts >= 3 and not any(p["id"] == product.id for p in found_products):
                    found_products.append({
                        "id": product.id,
                        "name": product.name or "",
                        "description": product.description or None,
                        "line": product.line or "",
                        "type": product.type or "",
                        "finish": product.finish or None,
                        "color_hex": product.color_hex or None,
                        "image_url": product.image_url or None,
                        "price": float(product.price) if product.price is not None else None,
                        "purchase_link": product.purchase_link or None,
                    })

    return found_products[:5]  # Limit to 5 products


def extract_product_mentions(message: str, db: Session) -> list[dict]:
    """Extract product mentions from message and return matching products."""
    # Always search for products when user asks about painting
    # Look for product-related keywords
    product_keywords = [
        "paint", "primer", "finish", "decorative", "automotive", "industrial",
        "woodline", "matt", "gloss", "silk", "enamel", "acrylic", "roof", "wall",
        "interior", "exterior", "house", "car", "vehicle", "wood", "color", "paint",
        "coating", "varnish", "sealer", "base", "water", "solvent"
    ]

    message_lower = message.lower()
    has_product_keywords = any(
        keyword in message_lower for keyword in product_keywords)

    # Be more aggressive - search if there are ANY painting-related terms
    # or if user is asking questions (what, how, which, recommend, suggest, need, want)
    question_words = ["what", "how", "which", "recommend",
                      "suggest", "need", "want", "should", "can"]
    has_question = any(word in message_lower for word in question_words)

    # If no keywords and no questions, still try a basic search
    if not has_product_keywords and not has_question:
        # Only skip if message is very short and clearly not about products
        if len(message.split()) < 3:
            return []

    products = []

    # First, try to extract products mentioned by name in the message
    named_products = extract_products_from_text(message, db)
    if named_products:
        products.extend(named_products)

    # Search for products using RAG
    rag_results = search_products_rag(message, k=5)
    rag_ids = [int(r["id"]) for r in rag_results if "id" in r]

    if rag_ids:
        rag_products = db.query(Product).filter(
            Product.id.in_(rag_ids)).limit(5).all()
        seen_ids = {p["id"] for p in products}
        for rp in rag_products:
            if rp.id not in seen_ids:
                products.append({
                    "id": rp.id,
                    "name": rp.name or "",
                    "description": rp.description or None,
                    "line": rp.line or "",
                    "type": rp.type or "",
                    "finish": rp.finish or None,
                    "color_hex": rp.color_hex or None,
                    "image_url": rp.image_url or None,
                    "price": float(rp.price) if rp.price is not None else None,
                    "purchase_link": rp.purchase_link or None,
                })
                seen_ids.add(rp.id)

    # If we still don't have enough products, do keyword search as fallback
    if len(products) < 3:
        # Extract key terms from message
        keywords = []
        if "roof" in message_lower or "roofing" in message_lower:
            keywords.append("industrial")
            keywords.append("exterior")
        if "wall" in message_lower or "interior" in message_lower or "room" in message_lower:
            keywords.append("decorative")
        if "car" in message_lower or "vehicle" in message_lower or "automotive" in message_lower:
            keywords.append("automotive")
        if "wood" in message_lower or "timber" in message_lower:
            keywords.append("woodline")
        if "primer" in message_lower or "prime" in message_lower:
            keywords.append("primer")
        if "floor" in message_lower:
            keywords.append("industrial")
            keywords.append("decorative")

        if keywords:
            from sqlalchemy import or_
            keyword_products = (
                db.query(Product)
                .filter(or_(*[Product.line.ilike(f"%{kw}%") for kw in keywords]))
                .limit(5 - len(products))
                .all()
            )
            seen_ids = {p["id"] for p in products}
            for kp in keyword_products:
                if kp.id not in seen_ids:
                    products.append({
                        "id": kp.id,
                        "name": kp.name or "",
                        "description": kp.description or None,
                        "line": kp.line or "",
                        "type": kp.type or "",
                        "finish": kp.finish or None,
                        "color_hex": kp.color_hex or None,
                        "image_url": kp.image_url or None,
                        "price": float(kp.price) if kp.price is not None else None,
                        "purchase_link": kp.purchase_link or None,
                    })
                    seen_ids.add(kp.id)

    # If still no products and message seems painting-related, get some default products
    if len(products) == 0 and has_product_keywords:
        # Get a few popular products as fallback
        default_products = db.query(Product).limit(3).all()
        for dp in default_products:
            products.append({
                "id": dp.id,
                "name": dp.name or "",
                "description": dp.description or None,
                "line": dp.line or "",
                "type": dp.type or "",
                "finish": dp.finish or None,
                "color_hex": dp.color_hex or None,
                "image_url": dp.image_url or None,
                "price": float(dp.price) if dp.price is not None else None,
                "purchase_link": dp.purchase_link or None,
            })

    return products[:5]  # Limit to 5 products


async def openai_stream(user_message: str, db: Session, history: list[dict] | None = None) -> AsyncGenerator[bytes, None]:
    """
    Stream responses from OpenAI GPT-4o mini.
    Also handles image generation requests.
    Uses conversation history to maintain context.
    """
    # Special-case: branch / location queries should be answered directly
    # from our dummy Branch + Stock data without calling the LLM.
    if is_branch_query(user_message):
        branch_text = build_branch_response(user_message, db)
        yield branch_text.encode("utf-8")
        return

    if not settings.openai_api_key:
        error_msg = "OpenAI API key not configured. Please set OPENAI_API_KEY in .env file."
        yield error_msg.encode("utf-8")
        return

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key)

        # Extract product mentions FIRST
        products = extract_product_mentions(user_message, db)

        # Enhance user message with product context for LLM
        enhanced_user_message = user_message
        if products:
            product_names = [p["name"] for p in products]
            enhanced_user_message = f"{user_message}\n\n[Available Nash Paints products that match this request: {', '.join(product_names)}. Make sure to recommend these specific products by name in your response.]"

        # Extract previous images from history for context
        previous_images = extract_previous_images(history)

        # Build messages array with conversation history
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # Add conversation history if provided
        if history:
            for msg in history:
                # Only include user and assistant messages (skip system messages from history)
                if msg.get("role") in ["user", "assistant"]:
                    content = msg.get("content", "")
                    # If assistant message had images, mention them in the context
                    if msg.get("images") and msg.get("role") == "assistant":
                        image_count = len(msg["images"]) if isinstance(
                            msg["images"], list) else 0
                        if image_count > 0:
                            content += f" [Note: In this response, I generated {image_count} image(s).]"
                    messages.append({
                        "role": msg["role"],
                        "content": content
                    })

        # Add current user message
        current_user_content = enhanced_user_message if products else user_message

        # Check if user wants to generate an image
        if should_generate_image(user_message):
            # Check if this is a reference to a previous image
            is_image_reference = detect_image_reference(user_message)

            # Get text response first (non-streaming for simplicity)
            if is_image_reference and previous_images:
                enhanced_message = f"{user_message}\n\n[I'll modify the previous image as requested, maintaining the same scene and composition while adding the requested elements.]"
            else:
                enhanced_message = f"{user_message}\n\n[I'll generate a visual representation for you.]"

            messages.append(
                {"role": "user", "content": enhanced_user_message if products else enhanced_message})

            text_response = client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                stream=False,
                temperature=0.7,
            )

            text_content = text_response.choices[0].message.content or ""

            # If referencing previous image, make sure the response acknowledges it
            if is_image_reference and previous_images:
                if "previous" not in text_content.lower() and "same" not in text_content.lower():
                    text_content = f"I'll update the previous image with your requested changes. {text_content}"

            yield text_content.encode("utf-8")

            # Generate image with context about previous images AND the assistant's description/products
            image_prompt = generate_image_prompt(
                user_message,
                previous_images=previous_images,
                conversation_context=history,
                products=products,
                description=text_content,
            )
            image_url = await generate_image_with_openai(image_prompt)

            # Append image URL as JSON at the end
            if image_url:
                image_data = json.dumps({"image_url": image_url})
                yield f"\n\n[IMAGE:{image_data}]".encode("utf-8")
            else:
                yield "\n\n(I apologize, but I couldn't generate the image at this time.)".encode("utf-8")

            # Extract products from the assistant's response text as well
            # This catches products mentioned in the response that weren't in the user's message
            response_products = extract_products_from_text(text_content, db)

            # Merge with products from user message, avoiding duplicates
            all_products = products.copy()
            seen_ids = {p["id"] for p in products}
            for rp in response_products:
                if rp["id"] not in seen_ids:
                    all_products.append(rp)
                    seen_ids.add(rp["id"])

            # If we found products from either source, include them
            if all_products:
                try:
                    products_data = json.dumps(
                        {"products": all_products}, ensure_ascii=False)
                    yield f"\n\n[PRODUCTS:{products_data}]".encode("utf-8")
                except Exception as e:
                    print(f"Error serializing products: {e}")
        else:
            # Regular text response with streaming
            messages.append({"role": "user", "content": current_user_content})

            response = client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                stream=True,
                temperature=0.7,
            )

            full_response = ""
            for chunk in response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content.encode("utf-8")

            # Extract products from the assistant's response text as well
            # This catches products mentioned in the response that weren't in the user's message
            response_products = extract_products_from_text(full_response, db)

            # Merge with products from user message, avoiding duplicates
            all_products = products.copy()
            seen_ids = {p["id"] for p in products}
            for rp in response_products:
                if rp["id"] not in seen_ids:
                    all_products.append(rp)
                    seen_ids.add(rp["id"])

            # If we found products from either source, include them
            if all_products:
                try:
                    products_data = json.dumps(
                        {"products": all_products}, ensure_ascii=False)
                    yield f"\n\n[PRODUCTS:{products_data}]".encode("utf-8")
                except Exception as e:
                    print(f"Error serializing products: {e}")

    except ImportError:
        error_msg = "OpenAI package not installed. Run: pip install openai"
        yield error_msg.encode("utf-8")
    except Exception as e:
        error_msg = f"Error calling OpenAI: {str(e)}"
        yield error_msg.encode("utf-8")


async def fake_llm_stream(user_message: str) -> AsyncGenerator[bytes, None]:
    """
    Placeholder streaming generator when OpenAI is not configured.
    """
    response = (
        "Thanks for reaching out to Nash Paints! "
        "This is a placeholder response from the AI Consultant. "
        "Please configure OPENAI_API_KEY in your .env file to enable real AI responses."
    )
    chunk_size = 40
    for i in range(0, len(response), chunk_size):
        yield response[i: i + chunk_size].encode("utf-8")


@router.post("/chat")
async def chat(req: ChatRequest, db: Session = Depends(get_db)):
    """
    Streaming chat endpoint that returns a text stream.
    Frontend can consume via fetch + ReadableStream.
    Accepts conversation history to maintain context.
    """
    # Convert history to dict format if provided
    history = None
    if req.history:
        history = [
            {
                "role": msg.role,
                "content": msg.content,
                "images": msg.images if hasattr(msg, 'images') and msg.images else None
            }
            for msg in req.history
        ]

    if settings.openai_api_key:
        return StreamingResponse(openai_stream(req.message, db, history), media_type="text/plain")
    else:
        return StreamingResponse(fake_llm_stream(req.message), media_type="text/plain")
