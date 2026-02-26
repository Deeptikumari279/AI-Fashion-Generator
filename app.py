import gradio as gr
import google.generativeai as genai
import os
from database import *
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import matplotlib.pyplot as plt
import pandas as pd

init_db()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
text_model = genai.GenerativeModel("gemini-pro")
image_model = genai.GenerativeModel("gemini-pro-vision")

current_user = None
current_role = None

# ---------------- AUTH ----------------

def register(username, password):
    add_user(username, password)
    return "Registration Successful"

def login(username, password):
    global current_user, current_role
    user = check_user(username, password)
    if user:
        current_user, current_role = user
        return f"Welcome {current_user} ({current_role})"
    return "Invalid credentials"

# ---------------- AI GENERATION ----------------

def generate_design(prompt):
    global current_user
    if not current_user:
        return "Login First", None, None

    response = text_model.generate_content(
        f"Create professional fashion design description: {prompt}"
    )

    design_text = response.text

    image_prompt = f"High fashion clothing design sketch of {prompt}"
    image_response = image_model.generate_content(image_prompt)

    image_path = f"{prompt.replace(' ','_')}.png"
    with open(image_path, "wb") as f:
        f.write(image_response.parts[0].inline_data.data)

    save_history(current_user, prompt, design_text, image_path)

    product_link = "https://www.amazon.in/s?k=" + prompt.replace(" ", "+")

    return design_text, image_path, product_link

# ---------------- PDF EXPORT ----------------

def generate_pdf(design_text):
    file_name = "Fashion_Report.pdf"
    doc = SimpleDocTemplate(file_name)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("AI Fashion Design Report", styles["Heading1"]))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(design_text, styles["BodyText"]))

    doc.build(elements)
    return file_name

# ---------------- HISTORY ----------------

def show_history():
    global current_user
    data = get_history(current_user)
    return "\n\n".join([f"{d[0]}\n{d[1]}" for d in data])

# ---------------- ADMIN DASHBOARD ----------------

def admin_users():
    if current_role != "admin":
        return "Access Denied"
    users = get_all_users()
    return "\n".join([f"{u[0]} ({u[1]})" for u in users])

# ---------------- ANALYTICS ----------------

def usage_graph():
    data = get_usage_data()
    if not data:
        return None

    df = pd.DataFrame(data, columns=["User", "Designs"])
    plt.figure()
    plt.bar(df["User"], df["Designs"])
    plt.xlabel("User")
    plt.ylabel("Design Count")
    plt.title("Usage Analytics")
    plt.xticks(rotation=45)
    graph_path = "usage.png"
    plt.savefig(graph_path)
    plt.close()

    return graph_path

# ---------------- UI ----------------

with gr.Blocks() as demo:
    gr.Markdown("# 👗 AI Fashion Design Generator PRO (Production)")

    with gr.Tab("Login"):
        u = gr.Textbox(label="Username")
        p = gr.Textbox(label="Password", type="password")
        log = gr.Button("Login")
        reg = gr.Button("Register")
        status = gr.Textbox()
        log.click(login, [u, p], status)
        reg.click(register, [u, p], status)

    with gr.Tab("Generate"):
        prompt = gr.Textbox(label="Enter Fashion Idea")
        gen = gr.Button("Generate Design")
        design_output = gr.Textbox(label="Design Description")
        image_output = gr.Image(label="Generated Design")
        product_output = gr.Textbox(label="Smart Product Link")
        pdf_btn = gr.Button("Download PDF")
        pdf_file = gr.File()

        gen.click(generate_design, prompt,
                  [design_output, image_output, product_output])
        pdf_btn.click(generate_pdf, design_output, pdf_file)

    with gr.Tab("History"):
        h_btn = gr.Button("Show My Designs")
        h_out = gr.Textbox()
        h_btn.click(show_history, None, h_out)

    with gr.Tab("Admin Dashboard"):
        a_btn = gr.Button("View Users")
        a_out = gr.Textbox()
        a_btn.click(admin_users, None, a_out)

    with gr.Tab("Analytics"):
        g_btn = gr.Button("Show Usage Graph")
        g_img = gr.Image()
        g_btn.click(usage_graph, None, g_img)

demo.launch()