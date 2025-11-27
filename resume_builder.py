import streamlit as st
from fpdf import FPDF
import base64

# --- PDF GENERATION LOGIC ---
def create_pdf(template, name, email, phone, linkedin, github, portfolio, summary, education, experience, skills, projects):
    pdf = FPDF()
    pdf.add_page()
    
    # --- COLORS & FONTS CONFIGURATION ---
    # Default (Classic)
    header_font = 'Arial'
    body_font = 'Arial'
    header_color = (0, 0, 0) # Black
    accent_color = (0, 0, 0)
    
    if template == "Modern":
        header_color = (0, 51, 102) # Dark Blue
        accent_color = (100, 100, 100) # Grey for subtext
    elif template == "Creative":
        header_color = (0, 102, 51) # Green
        accent_color = (0, 0, 0)
    
    # --- HEADER SECTION ---
    pdf.set_text_color(*header_color)
    pdf.set_font(header_font, 'B', 24)
    # Center align for Classic/Creative, Left for Modern
    align_mode = 'L' if template == "Modern" else 'C'
    pdf.cell(0, 10, name, ln=True, align=align_mode)
    
    # Contact Info Line
    pdf.set_text_color(0, 0, 0)
    pdf.set_font(body_font, '', 10)
    
    # Construct contact string
    contact_parts = [email, phone]
    contact_text = " | ".join([p for p in contact_parts if p])
    pdf.cell(0, 6, contact_text, ln=True, align=align_mode)
    
    # Links Line
    links = []
    if linkedin: links.append("LinkedIn")
    if github: links.append("GitHub")
    if portfolio: links.append("Portfolio")
    
    if links:
        # We print links manually to make them clickable (basic implementation)
        pdf.set_font(body_font, 'U', 10)
        pdf.set_text_color(0, 0, 255) # Blue for links
        
        # Calculate starting X for centering if needed
        full_text = "   ".join(links)
        width = pdf.get_string_width(full_text)
        if align_mode == 'C':
            pdf.set_x((210 - width) / 2)
            
        if linkedin:
            pdf.cell(pdf.get_string_width("LinkedIn"), 6, "LinkedIn", link=linkedin)
            pdf.cell(5, 6, "   ")
        if github:
            pdf.cell(pdf.get_string_width("GitHub"), 6, "GitHub", link=github)
            pdf.cell(5, 6, "   ")
        if portfolio:
            pdf.cell(pdf.get_string_width("Portfolio"), 6, "Portfolio", link=portfolio)
        
        pdf.ln(8) # Line break after links
    else:
        pdf.ln(4)

    pdf.set_text_color(0, 0, 0) # Reset color
    
    # --- SEPARATOR ---
    if template == "Modern":
        pdf.set_line_width(0.5)
        pdf.set_draw_color(*header_color)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)

    # --- HELPER FUNCTION FOR SECTIONS ---
    def add_section(title, content):
        if content:
            pdf.ln(4)
            pdf.set_font(header_font, 'B', 14)
            pdf.set_text_color(*header_color)
            
            if template == "Modern":
                pdf.cell(0, 8, title.upper(), ln=True)
                pdf.set_line_width(0.2)
                pdf.set_draw_color(200, 200, 200)
                pdf.line(10, pdf.get_y(), 200, pdf.get_y())
                pdf.ln(2)
            else:
                pdf.cell(0, 8, title, ln=True)
                
            pdf.set_font(body_font, '', 11)
            pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(0, 5, content)
            pdf.ln(2)

    # --- BODY SECTIONS ---
    add_section("Professional Summary", summary)
    add_section("Work Experience", experience)
    add_section("Education", education)
    add_section("Skills", skills)
    add_section("Projects", projects)

    return pdf.output(dest="S").encode("latin-1")

# --- UI SETUP ---
st.set_page_config(page_title="FlowCV Clone Builder", page_icon="📝", layout="wide")

st.title("📝 Resume Builder")
st.markdown("Create a professional resume in minutes. **Choose a template**, fill in the **sections**, and **download**.")

# --- SIDEBAR INPUTS ---
with st.sidebar:
    st.header("⚙️ Configuration")
    template_choice = st.selectbox("Choose Template", ["Classic", "Modern", "Creative"])
    
    st.markdown("---")
    
    with st.expander("1. Personal Details", expanded=True):
        name = st.text_input("Full Name", "Alex Smith")
        email = st.text_input("Email", "alex@example.com")
        phone = st.text_input("Phone", "+1 555 0199")

    with st.expander("2. Social Links"):
        st.caption("These will be clickable in the PDF.")
        linkedin = st.text_input("LinkedIn URL")
        github = st.text_input("GitHub URL")
        portfolio = st.text_input("Portfolio Website")

    with st.expander("3. Professional Summary"):
        summary = st.text_area("Summary", "Passionate developer with 5+ years of experience in building scalable web applications.", height=100)

    with st.expander("4. Experience"):
        st.caption("Tip: Use hyphens (-) for bullet points.")
        experience = st.text_area("Work History", 
            "Senior Developer | Tech Solutions Inc.\n2020 - Present\n- Led a team of 5 developers.\n- Improved system performance by 30%.\n\nJunior Developer | WebCorp\n2018 - 2020\n- Developed frontend components using React.", height=200)

    with st.expander("5. Education"):
        education = st.text_area("Education", "B.Sc. Computer Science\nState University\n2014 - 2018", height=100)

    with st.expander("6. Skills"):
        skills = st.text_area("Skills", "Python, Streamlit, SQL, Docker, AWS, React", height=100)
        
    with st.expander("7. Projects"):
        projects = st.text_area("Key Projects", "E-commerce Platform\n- Built a full-stack shop using Django.\n\nResume Builder App\n- Created an automated PDF generator using Python.", height=150)

# --- LIVE PREVIEW ---
st.subheader("Live Preview")

# Dynamic CSS based on template
css_styles = {
    "Classic": """
        .header { text-align: center; color: black; }
        .name { font-size: 32px; font-weight: bold; margin-bottom: 5px; }
        .contact { font-size: 14px; color: #555; }
        .section-title { font-size: 20px; font-weight: bold; margin-top: 20px; border-bottom: 2px solid black; padding-bottom: 5px; }
    """,
    "Modern": """
        .header { text-align: left; color: #333; }
        .name { font-size: 36px; font-weight: bold; color: #003366; }
        .contact { font-size: 14px; color: #666; margin-bottom: 20px; }
        .section-title { font-size: 18px; font-weight: bold; color: #003366; text-transform: uppercase; margin-top: 20px; border-bottom: 1px solid #ccc; padding-bottom: 5px; }
    """,
    "Creative": """
        .header { text-align: center; color: black; }
        .name { font-size: 34px; font-weight: bold; color: #006633; }
        .contact { font-size: 14px; color: #444; }
        .section-title { font-size: 22px; font-weight: bold; color: #006633; margin-top: 25px; border-bottom: 2px dashed #006633; padding-bottom: 5px; }
    """
}

# Render CSS
st.markdown(f"<style>{css_styles[template_choice]}</style>", unsafe_allow_html=True)

# Preview HTML
link_html = []
if linkedin: link_html.append(f'<a href="{linkedin}" target="_blank">LinkedIn</a>')
if github: link_html.append(f'<a href="{github}" target="_blank">GitHub</a>')
if portfolio: link_html.append(f'<a href="{portfolio}" target="_blank">Portfolio</a>')
links_str = " | ".join(link_html)

preview_html = f"""
<div class="header">
    <div class="name">{name}</div>
    <div class="contact">{email} | {phone}</div>
    <div class="contact">{links_str}</div>
</div>

<div class="section-title">Professional Summary</div>
<div>{summary}</div>

<div class="section-title">Work Experience</div>
<div style="white-space: pre-wrap;">{experience}</div>

<div class="section-title">Education</div>
<div style="white-space: pre-wrap;">{education}</div>

<div class="section-title">Skills</div>
<div>{skills}</div>

<div class="section-title">Projects</div>
<div style="white-space: pre-wrap;">{projects}</div>
"""

# Display Preview in a Container with a border
with st.container(border=True):
    st.markdown(preview_html, unsafe_allow_html=True)

st.divider()

# --- DOWNLOAD BUTTON ---
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if st.button("Generate & Download PDF", type="primary", use_container_width=True):
        try:
            pdf_bytes = create_pdf(template_choice, name, email, phone, linkedin, github, portfolio, summary, education, experience, skills, projects)
            
            b64 = base64.b64encode(pdf_bytes).decode()
            href = f'<a href="data:application/octet-stream;base64,{b64}" download="{name.replace(" ", "_")}_Resume.pdf" style="text-decoration:none;">' \
                   f'<button style="width:100%; background-color:#4CAF50; color:white; padding:12px; border:none; border-radius:5px; cursor:pointer; font-weight:bold; font-size:16px;">' \
                   f'✅ Click Here to Download PDF</button></a>'
            
            st.markdown(href, unsafe_allow_html=True)
            st.success("Resume generated successfully!")
        except Exception as e:
            st.error(f"An error occurred while generating the PDF: {e}")