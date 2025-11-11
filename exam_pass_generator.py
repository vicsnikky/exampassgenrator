import streamlit as st
from fpdf import FPDF
import base64
import os
from datetime import datetime


class DocumentPDF(FPDF):
    def header(self):
        if os.path.exists(self.logo_path):
            self.image(self.logo_path, 80, 10, 50)
        self.set_font("Arial", "B", 16)
        self.ln(30)
        self.cell(0, 10, "Fenster International School", ln=True, align="C")
        self.set_font("Arial", "B", 14)
        self.cell(0, 10, self.doc_title, ln=True, align="C")
        self.ln(10)

    def footer(self):
        self.set_y(-30)
        self.set_font("Arial", "I", 10)
        self.cell(0, 10, "---------------------------------------------", ln=True, align="C")
        self.cell(0, 10, "Signature of Examination Officer", ln=True, align="C")
        self.ln(5)
        self.cell(0, 10, f"Issued on: {datetime.now().strftime('%B %d, %Y')}", align="C")

    def generate(self, student_name, student_class, subjects, logo_path, doc_title):
        self.logo_path = logo_path
        self.doc_title = doc_title
        self.add_page()
        self.set_font("Arial", "", 12)

        # Draw border
        self.set_line_width(0.5)
        self.rect(10, 10, 190, 277)

        self.cell(200, 10, f"Name: {student_name}", ln=True)
        self.cell(200, 10, f"Class: {student_class}", ln=True)
        self.cell(200, 10, "Subjects:", ln=True)
        self.ln(5)
        for subject in subjects:
            self.cell(200, 8, f"- {subject}", ln=True)

        self.ln(10)
        if doc_title == "Exam Pass":
            self.cell(200, 10, "Status: Cleared for Examination", ln=True)
        else:
            self.cell(200, 10, "Status: Eligible for Course Form", ln=True)

        pdf_bytes = self.output(dest="S").encode("latin1")
        return pdf_bytes


def generate_pdf(student_name, student_class, subjects, doc_type, logo_path):
    pdf = DocumentPDF()
    return pdf.generate(student_name, student_class, subjects, logo_path, doc_type)


def exam_pass_generator():
    st.image("fenster-logo.png", width=120)
    st.title("Fenster International School")
    st.subheader("School Exam Pass Generator")

    with st.form("exam_pass_form"):
        student_name = st.text_input("Enter Student Name")
        has_paid = st.radio("Has the student made any payment?", ("Yes", "No"))
        student_class = st.selectbox("Select Student Class", ["JSS1", "JSS2", "SS1", "SS2"])
        amount_paid = 0
        if has_paid == "Yes":
            amount_paid = st.number_input("Enter Amount Paid", min_value=0.0, step=1000.0)
        submitted = st.form_submit_button("Generate Result")

    if submitted:
        full_fee = 100000
        average_fee = full_fee / 2

        if not student_name:
            st.error("Please enter the student's name.")
            return

        subjects = {
            "JSS1": ["Mathematics", "English", "Basic Science", "Social Studies", "Civic Education"],
            "JSS2": ["Mathematics", "English", "Basic Technology", "Computer Studies", "Home Economics"],
            "SS1": ["Mathematics", "English", "Physics", "Chemistry", "Biology"],
            "SS2": ["Mathematics", "English", "Economics", "Government", "Literature"]
        }
        selected_subjects = subjects.get(student_class, ["General Studies", "English", "Mathematics"])

        if has_paid == "No" or amount_paid <= 0:
            st.error(f"{student_name} has not made any valid payment.")
            st.warning("You cannot have an exam pass or course form.")
            return

        if amount_paid >= full_fee:
            st.success("Payment Status: Fully Paid")
            st.markdown("---")
            st.markdown("### Exam Pass Details")
            st.write(f"Name: {student_name}")
            st.write(f"Class: {student_class}")
            st.write("Subjects:")
            for subject in selected_subjects:
                st.write(f"- {subject}")
            st.write("Status: Cleared for Examination")

            pdf_data = generate_pdf(student_name, student_class, selected_subjects, "Exam Pass", "fenster-logo.png")
            b64_pdf = base64.b64encode(pdf_data).decode("utf-8")
            href = f'<a href="data:application/octet-stream;base64,{b64_pdf}" download="{student_name}_Exam_Pass.pdf">Download Exam Pass (PDF)</a>'
            st.markdown(href, unsafe_allow_html=True)

        elif amount_paid >= average_fee:
            st.warning("Partial Payment: Above Average")
            st.info(f"{student_name} can receive a course form but not the exam pass yet.")

            pdf_data = generate_pdf(student_name, student_class, selected_subjects, "Course Form", "fenster-logo.png")
            b64_pdf = base64.b64encode(pdf_data).decode("utf-8")
            href = f'<a href="data:application/octet-stream;base64,{b64_pdf}" download="{student_name}_Course_Form.pdf">Download Course Form (PDF)</a>'
            st.markdown(href, unsafe_allow_html=True)

        else:
            st.error("Partial Payment Below Average")
            st.warning(f"Sorry {student_name}, you cannot have the course form or exam pass until your payment is above average.")


if __name__ == "__main__":
    exam_pass_generator()
