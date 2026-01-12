import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN


# ---------------- TEXT FIT HELPER ---------------- #
def fit_text_to_box(lines, max_lines=6, max_chars=90):
   
    if not lines:
        return ["Content unavailable."]

    fitted = []

    for line in lines:
        if not isinstance(line, str):
            line = str(line)

        line = line.strip()
        if not line:
            continue

        if len(line) > max_chars:
            line = line[:max_chars].rsplit(" ", 1)[0] + "…"

        fitted.append(line)

        if len(fitted) >= max_lines:
            break

    return fitted or ["Content unavailable."]


# ---------------- BACKGROUND ---------------- #
def _set_background(slide, image_path, prs):
    if image_path and os.path.exists(image_path):
        slide.shapes.add_picture(
            image_path,
            Inches(0), Inches(0),
            width=prs.slide_width,
            height=prs.slide_height
        )


# ---------------- TITLE SLIDE ---------------- #
def _title_slide(slide, title, subtitle, dark):
    color = RGBColor(255, 255, 255) if dark else RGBColor(0, 0, 0)

    # Title
    tb = slide.shapes.add_textbox(Inches(1), Inches(1.4), Inches(8), Inches(1.3))
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True

    title = title or "Presentation"
    if len(title) > 60:
        title = title[:57] + "…"

    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.font.color.rgb = color
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    sub = slide.shapes.add_textbox(Inches(1), Inches(2.8), Inches(8), Inches(1))
    tf2 = sub.text_frame
    tf2.word_wrap = True

    subtitle = subtitle or ""
    if len(subtitle) > 80:
        subtitle = subtitle[:77] + "…"

    tf2.text = subtitle
    tf2.paragraphs[0].font.size = Pt(24)
    tf2.paragraphs[0].font.color.rgb = color
    tf2.paragraphs[0].alignment = PP_ALIGN.CENTER


# ---------------- SLIDE TITLE ---------------- #
def _slide_title(slide, title, dark):
    color = RGBColor(255, 255, 255) if dark else RGBColor(0, 0, 0)

    shift_right = "Crystal Edge"
    shift_left="Polygonal Ice"
    left = Inches(2.8) if shift_right else Inches(1.0)
    size_width = Inches(7.4) if shift_right else Inches(9)
    left = Inches(2.0) if shift_left else left
    size_width = Inches(6.4) if shift_left else size_width
    tb = slide.shapes.add_textbox(
        left,
        Inches(0.5),
        size_width,
        Inches(0.8)
    )
    tf = tb.text_frame
    tf.word_wrap = True

    title = title or "Slide"
    if len(title) > 60:
        title = title[:57] + "…"

    tf.text = title
    p = tf.paragraphs[0]
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = color
    p.alignment = PP_ALIGN.CENTER


# ---------------- SLIDE BODY ---------------- #
def _slide_body(slide, content, dark):
    if isinstance(content, str):
        content = [content]

    content = fit_text_to_box(content, max_lines=6, max_chars=90)

    color = RGBColor(255, 255, 255) if dark else RGBColor(0, 0, 0)
    shift_right = "Crystal Edge"
    shift_left="Polygonal Ice"
    left = Inches(2.6) if shift_right else Inches(1.0)
    size_width = Inches(7.4) if shift_right else Inches(9)
    size_width = Inches(6.4) if shift_left else size_width
    left = Inches(2.0) if shift_left else left
    tb = slide.shapes.add_textbox(
        left,
        Inches(1.5),
        size_width,
        Inches(0.8)
    )
    tf = tb.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.auto_size = None  # IMPORTANT: disable auto resize

    p = tf.paragraphs[0]
    p.text = content[0]
    p.font.size = Pt(20)
    p.font.color.rgb = color
    p.level = 0

    for line in content[1:]:
        para = tf.add_paragraph()
        para.text = line
        para.font.size = Pt(20)
        para.font.color.rgb = color
        para.level = 0


# ---------------- MAIN BUILDER ---------------- #
class PPTBuilder:
    def create_presentation(self, topic_details: dict, save_path: str, template_info: dict):
        prs = Presentation()
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(5.625)

        bg = template_info.get("bg")
        dark = template_info.get("is_dark", False)

        slides = topic_details.get("content_slides")
        if not slides or not isinstance(slides, list):
            raise RuntimeError("No slides to generate.")

        # ---- TITLE SLIDE ----
        s0 = prs.slides.add_slide(prs.slide_layouts[6])
        _set_background(s0, bg, prs)
        _title_slide(
            s0,
            topic_details.get("title"),
            topic_details.get("subtitle"),
            dark
        )

        # ---- CONTENT SLIDES ----
        for slide_data in slides:
            s = prs.slides.add_slide(prs.slide_layouts[6])
            _set_background(s, bg, prs)

            _slide_title(s, slide_data.get("title"), dark)
            _slide_body(s, slide_data.get("content"), dark)

        prs.save(save_path)
