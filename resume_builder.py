import streamlit as st
from fpdf import FPDF
import base64
from PIL import Image, ImageOps, ImageDraw
import tempfile
import os

# --- SESSION STATE INITIALIZATION ---
# Initialize session state for dynamic fields if not already present
if 'init' not in st.session_state:
    st.session_state.init = True
    st.session_state.experience = [{'title': 'Senior Developer', 'company': 'Tech Solutions', 'period': '2021 - Present', 'desc': '- Led a team of 5 engineers.\n- Optimized cloud infrastructure.'}]
    st.session_state.education = [{'degree': 'B.Sc. Computer Science', 'school': 'State University', 'period': '2017 - 2021'}]
    st.session_state.projects = [{'name': 'E-commerce App', 'desc': 'Built a fully functional shop using React and Django.'}]
    st.session_state.skills = "Python, Streamlit, SQL, AWS, Docker, React"
    st.session_state.summary = "Dedicated software engineer with a passion for building scalable web applications."
    # Default order of sections
    st.session_state.section_order = ["Summary", "Experience", "Education", "Skills", "Projects"]
    # Default headers (renamable)
    st.session_state.headers = {
        "Summary": "Professional Summary",
        "Education": "Education",
        "Experience": "Work Experience",
        "Skills": "Skills",
        "Projects": "Key Projects"
    }

# --- HELPER FUNCTIONS ---

def crop_image_circular(image):
    """Crops an image to a circle with transparency."""
    # Convert to RGB to ensure compatibility
    image = image.convert("RGB")
    mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0) + image.size, fill=255)
    output = ImageOps.fit(image, mask.size, centering=(0.5, 0.5))
    output.putalpha(mask)
    return output

def hex_to_rgb(hex_color):
    """Converts hex color string to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

# --- PDF GENERATION ENGINE ---
def create_pdf(details, design):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    # 1. Force White Background
    pdf.set_fill_color(255, 255, 255) 
    pdf.rect(0, 0, 210, 297, 'F')
    
    # Design Variables
    primary_color = hex_to_rgb(design['primary_color'])
    header_font = 'Arial'
    body_font = 'Arial'
    
    # --- HEADER & PHOTO LAYOUT LOGIC ---
    
    # Defaults
    top_margin = 10
    left_margin = 10
    right_margin = 10
    photo_size = 35
    
    # Y Position cursor
    cursor_y = top_margin
    
    # Photo Logic
    photo_path = None
    if details['photo_file'] and design['show_photo']:
        try:
            img = Image.open(details['photo_file'])
            if design['photo_shape'] == "Circular":
                img = crop_image_circular(img)
            
            # Save temp file for FPDF
            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
                img.save(tmp, format="PNG")
                photo_path = tmp.name
        except Exception as e:
            st.error(f"Error processing image: {e}")

    # Header Alignment Logic (Text vs Photo)
    # We define text_start_x and text_width based on photo position
    
    text_x = left_margin
    text_w = 190 # Full width (210 - 10 - 10)
    header_align = design['text_align'][0].upper() # L, C, R
    
    if photo_path:
        if design['photo_pos'] == "Top-Left":
            # Photo Left, Text Right
            pdf.image(photo_path, x=left_margin, y=top_margin, w=photo_size)
            text_x = left_margin + photo_size + 5
            text_w = 190 - photo_size - 5
            cursor_y = top_margin + 5 # Align text slightly down relative to image top
            
        elif design['photo_pos'] == "Top-Right":
            # Photo Right, Text Left
            pdf.image(photo_path, x=210 - right_margin - photo_size, y=top_margin, w=photo_size)
            text_w = 190 - photo_size - 5
            cursor_y = top_margin + 5
            
        elif design['photo_pos'] == "Top-Center":
            # Photo Center, Text Below
            x_center = (210 - photo_size) / 2
            pdf.image(photo_path, x=x_center, y=top_margin, w=photo_size)
            cursor_y = top_margin + photo_size + 5 # Push text down
    
    # Render Header Text
    pdf.set_y(cursor_y)
    pdf.set_x(text_x)
    
    # Name
    pdf.set_text_color(*primary_color)
    pdf.set_font(header_font, 'B', 24)
    pdf.cell(text_w, 10, details['name'], ln=True, align=header_align)
    
    # Contact Info
    pdf.set_x(text_x)
    pdf.set_text_color(50, 50, 50)
    pdf.set_font(body_font, '', 10)
    contact_info = f"{details['email']} | {details['phone']}"
    pdf.cell(text_w, 6, contact_info, ln=True, align=header_align)
    
    # Links
    links = [l for l in [details['linkedin'], details['github'], details['portfolio']] if l]
    if links:
        pdf.set_x(text_x)
        pdf.set_font(body_font, 'U', 9)
        pdf.set_text_color(0, 0, 255)
        pdf.cell(text_w, 6, "   ".join(links), ln=True, align=header_align)
    
    # Reset cursor for body sections
    # If photo was tall and text short, ensure we start below the photo
    if photo_path:
        max_y_photo = top_margin + photo_size + 5
        if pdf.get_y() < max_y_photo:
            pdf.set_y(max_y_photo)
            
        # Cleanup temp file
        try:
            os.unlink(photo_path)
        except:
            pass

    pdf.ln(5)
    
    # --- SECTIONS RENDERER ---
    
    def render_section_header(title):
        pdf.ln(2)
        pdf.set_font(header_font, 'B', 14)
        pdf.set_text_color(*primary_color)
        # Uppercase title
        pdf.cell(0, 8, title.upper(), ln=True, align='L')
        # Divider Line
        pdf.set_draw_color(*primary_color)
        pdf.set_line_width(0.5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(3)
        # Reset font for body
        pdf.set_text_color(0, 0, 0)
        pdf.set_font(body_font, '', 11)

    for section in design['order']:
        header_title = design['headers'].get(section, section)
        
        # SUMMARY
        if section == "Summary" and details['summary']:
            render_section_header(header_title)
            pdf.multi_cell(0, 5, details['summary'])
            pdf.ln(2)
            
        # SKILLS
        elif section == "Skills" and details['skills']:
            render_section_header(header_title)
            pdf.multi_cell(0, 5, details['skills'])
            pdf.ln(2)
            
        # EXPERIENCE
        elif section == "Experience" and details['experience']:
            render_section_header(header_title)
            for job in details['experience']:
                # Title & Date
                pdf.set_font(body_font, 'B', 11)
                pdf.cell(130, 6, job['title'], align='L')
                pdf.set_font(body_font, 'I', 11)
                pdf.cell(0, 6, job['period'], ln=True, align='R')
                # Company
                pdf.set_font(body_font, '', 11)
                pdf.cell(0, 6, job['company'], ln=True)
                # Desc
                pdf.set_font(body_font, '', 10)
                pdf.multi_cell(0, 5, job['desc'])
                pdf.ln(3)
                
        # EDUCATION
        elif section == "Education" and details['education']:
            render_section_header(header_title)
            for edu in details['education']:
                pdf.set_font(body_font, 'B', 11)
                pdf.cell(130, 6, edu['school'], align='L')
                pdf.set_font(body_font, 'I', 11)
                pdf.cell(0, 6, edu['period'], ln=True, align='R')
                
                pdf.set_font(body_font, '', 11)
                pdf.cell(0, 6, edu['degree'], ln=True)
                pdf.ln(3)
                
        # PROJECTS
        elif section == "Projects" and details['projects']:
            render_section_header(header_title)
            for proj in details['projects']:
                pdf.set_font(body_font, 'B', 11)
                pdf.cell(0, 6, proj['name'], ln=True)
                pdf.set_font(body_font, '', 10)
                pdf.multi_cell(0, 5, proj['desc'])
                pdf.ln(3)

    return pdf.output(dest="S").encode("latin-1")

# --- MAIN STREAMLIT UI ---
st.set_page_config(page_title="Ultimate Resume Builder", page_icon="📝", layout="wide")

st.title("📝 Ultimate Resume Builder")
st.markdown("Customize every aspect of your resume: **Layout, Photos, Sections, and Colors**.")

# Tabs for organization
tab_content, tab_design, tab_finish = st.tabs(["1. Edit Content", "2. Design & Layout", "3. Preview & Download"])

# --- TAB 1: CONTENT ---
with tab_content:
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("👤 Personal Info")
        name = st.text_input("Full Name", "Alex Smith")
        email = st.text_input("Email", "alex@example.com")
        phone = st.text_input("Phone", "+1 123 456 7890")
        
        st.subheader("🔗 Links")
        linkedin = st.text_input("LinkedIn", "linkedin.com/in/alex")
        github = st.text_input("GitHub", "github.com/alex")
        portfolio = st.text_input("Portfolio", "alex.dev")
        
        st.subheader("📝 Summary")
        st.session_state.summary = st.text_area("Professional Summary", st.session_state.summary, height=100)
        
        st.subheader("🛠 Skills")
        st.session_state.skills = st.text_area("Skills (comma separated)", st.session_state.skills)

    with col_right:
        # Dynamic Experience Section
        st.subheader("💼 Work Experience")
        for i, exp in enumerate(st.session_state.experience):
            with st.expander(f"Job {i+1}: {exp['title']}", expanded=False):
                exp['title'] = st.text_input(f"Job Title {i}", exp['title'])
                exp['company'] = st.text_input(f"Company {i}", exp['company'])
                exp['period'] = st.text_input(f"Period {i}", exp['period'])
                exp['desc'] = st.text_area(f"Description {i}", exp['desc'])
                if st.button(f"🗑️ Remove Job {i}", key=f"del_exp_{i}"):
                    st.session_state.experience.pop(i)
                    st.rerun()
        if st.button("➕ Add Job Position"):
            st.session_state.experience.append({'title': '', 'company': '', 'period': '', 'desc': ''})
            st.rerun()
            
        # Dynamic Education Section
        st.subheader("🎓 Education")
        for i, edu in enumerate(st.session_state.education):
            with st.expander(f"Education {i+1}: {edu['school']}", expanded=False):
                edu['school'] = st.text_input(f"School {i}", edu['school'])
                edu['degree'] = st.text_input(f"Degree {i}", edu['degree'])
                edu['period'] = st.text_input(f"Years {i}", edu['period'])
                if st.button(f"🗑️ Remove Education {i}", key=f"del_edu_{i}"):
                    st.session_state.education.pop(i)
                    st.rerun()
        if st.button("➕ Add Education"):
            st.session_state.education.append({'school': '', 'degree': '', 'period': ''})
            st.rerun()
            
        # Dynamic Projects Section
        st.subheader("🚀 Projects")
        for i, proj in enumerate(st.session_state.projects):
            with st.expander(f"Project {i+1}: {proj['name']}", expanded=False):
                proj['name'] = st.text_input(f"Project Name {i}", proj['name'])
                proj['desc'] = st.text_area(f"Project Details {i}", proj['desc'])
                if st.button(f"🗑️ Remove Project {i}", key=f"del_proj_{i}"):
                    st.session_state.projects.pop(i)
                    st.rerun()
        if st.button("➕ Add Project"):
            st.session_state.projects.append({'name': '', 'desc': ''})
            st.rerun()

# --- TAB 2: DESIGN ---
with tab_design:
    col_d1, col_d2 = st.columns(2)
    
    with col_d1:
        st.subheader("🎨 Theme & Colors")
        template = st.selectbox("Choose a Template Style", ["Professional (Black)", "Modern (Blue)", "Nature (Green)", "Creative (Purple)"])
        
        if "Blue" in template:
            def_color = "#003366"
        elif "Green" in template:
            def_color = "#2E7D32"
        elif "Purple" in template:
            def_color = "#6A1B9A"
        else:
            def_color = "#000000"
            
        primary_color = st.color_picker("Primary Color", def_color)
        text_align = st.radio("Header Text Alignment", ["Left", "Center", "Right"], horizontal=True)
        
        st.subheader("🖼️ Photo Settings")
        show_photo = st.toggle("Include Photo?", value=False)
        photo_file = st.file_uploader("Upload Photo", type=["jpg", "png", "jpeg"])
        photo_shape = st.radio("Photo Shape", ["Square", "Circular"], horizontal=True)
        photo_pos = st.selectbox("Photo Position", ["Top-Left", "Top-Center", "Top-Right"])

    with col_d2:
        st.subheader("📐 Section Order")
        st.markdown("Drag and drop to reorder sections:")
        st.session_state.section_order = st.multiselect(
            "Order", 
            options=["Summary", "Experience", "Education", "Skills", "Projects"],
            default=st.session_state.section_order
        )
        
        st.subheader("✏️ Rename Headers")
        st.caption("Change what the sections are called in the PDF.")
        for sec in ["Summary", "Experience", "Education", "Skills", "Projects"]:
            st.session_state.headers[sec] = st.text_input(f"Header for '{sec}'", st.session_state.headers[sec])

# --- TAB 3: DOWNLOAD ---
with tab_finish:
    st.header("Preview & Export")
    
    # Bundle Data
    details = {
        'name': name, 'email': email, 'phone': phone,
        'linkedin': linkedin, 'github': github, 'portfolio': portfolio,
        'summary': st.session_state.summary,
        'skills': st.session_state.skills,
        'experience': st.session_state.experience,
        'education': st.session_state.education,
        'projects': st.session_state.projects,
        'photo_file': photo_file
    }
    
    design = {
        'primary_color': primary_color,
        'text_align': text_align,
        'show_photo': show_photo,
        'photo_shape': photo_shape,
        'photo_pos': photo_pos,
        'order': st.session_state.section_order,
        'headers': st.session_state.headers
    }
    
    # Live HTML Preview (Simplified for speed)
    st.markdown("### Live Layout Check")
    with st.container(border=True):
        align_css = text_align.lower()
        st.markdown(f"""
        <div style="text-align: {align_css}; font-family: sans-serif; color: black;">
            <h1 style="color: {primary_color}; margin-bottom: 5px;">{name}</h1>
            <p>{email} | {phone}</p>
            <hr style="border-top: 2px solid {primary_color};">
            <p><em>(Detailed PDF preview will include all sections, photo, and exact formatting)</em></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Show sections in order
        for sec in st.session_state.section_order:
            st.markdown(f"**{st.session_state.headers[sec]}**")
    
    st.divider()
    
    if st.button("📄 Generate Final Resume PDF", type="primary", use_container_width=True):
        try:
            pdf_data = create_pdf(details, design)
            b64_pdf = base64.b64encode(pdf_data).decode('utf-8')
            
            href = f'<a href="data:application/pdf;base64,{b64_pdf}" download="{name}_Resume.pdf" style="text-decoration:none;">' \
                   f'<div style="background-color: #28a745; color: white; padding: 15px; text-align: center; border-radius: 5px; font-weight: bold; font-size: 18px;">' \
                   f'⬇️ CLICK HERE TO DOWNLOAD PDF</div></a>'
            
            st.markdown(href, unsafe_allow_html=True)
            st.success("Resume generated successfully!")
            
        except Exception as e:
            st.error(f"Error generating PDF: {e}")
