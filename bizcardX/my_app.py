

















import streamlit as st
from streamlit_option_menu import option_menu
import easyocr
from PIL import Image
import pandas as pd
import numpy as np
import re
import io
import sqlite3

def image_to_text(path):

  input_img = Image.open(path)

  #convert image to array format

  image_arr =np.array(input_img)

  readear = easyocr.Reader(['en'])
  text = readear.readtext(image_arr, detail=0)

  return text , input_img


def extracted_text(texts):
  extrd_dict={"NAME":[], "DESIGNATION":[], "COMPANY_NAME":[], "CONTACT":[], "EMAIL":[], "WEBSITE":[],
              "ADDRESS":[], "PINCODE":[]}

  extrd_dict["NAME"].append(texts[0])
  extrd_dict["DESIGNATION"].append(texts[1])

  for i in range(2,len(texts)):
    if texts[i].startswith("+") or (texts[i].replace("-","").isdigit() and "-" in texts[i]):
      extrd_dict["CONTACT"].append(texts[i])

    elif "@" in texts[i] and ".com" in texts[i]:
      extrd_dict["EMAIL"].append(texts[i])

    elif "WWW" in texts[i] or "www" in texts[i] or "Www" in texts[i] or "wWw" in texts[i] or "wwW" in texts[i]:
      small = texts[i].lower()
      extrd_dict["WEBSITE"].append(small)

    elif "Tamil Nadu" in texts[i] or "TamilNadu" in texts[i] or texts[i].isdigit():
      extrd_dict["PINCODE"].append(texts[i])

    elif re.match(r'^[A-Za-z]',texts[i]):
      extrd_dict["COMPANY_NAME"].append(texts[i])

    else:
      remove_colon= re.sub(r'[,;]','',texts[i])
      extrd_dict["ADDRESS"].append(remove_colon)


  for key,value in extrd_dict.items():
    if len(value)>0:
      concadenate= " ".join(value)
      extrd_dict[key] = [concadenate]

    else:
      value = "NA"
      extrd_dict[key]=[value]

  return extrd_dict




#streamlit code

st.set_page_config(layout = "wide")
st.title("EXTRACTING BUSINESS CARD DATA WITH 'OCR'")

with st.sidebar:
  select= option_menu("Main Menu",["Home", "Upload & Modifying", "Delete"])

if select == "Home":
  st.markdown("### :blue[**Technologies Used :**] Python,easy OCR, Streamlit, SQL, Pandas")

  st.write(
            "### :green[**About :**] Bizcard is a Python application designed to extract information from business cards.")
  st.write(
            '### The main purpose of Bizcard is to automate the process of extracting key details from business card images, such as the name, designation, company, contact information, and other relevant data. By leveraging the power of OCR (Optical Character Recognition) provided by EasyOCR, Bizcard is able to extract text from the images.')





elif select == "Upload & Modifying":
  img = st.file_uploader("Upload the Image", type = ["png","jpg", "jpeg"])

  if img is not None:
    st.image(img, width = 300)

    text_image, input_img= image_to_text(img)

    text_dict = extracted_text(text_image)

    if text_dict:
      st.success("TEXT IS EXTRACTED SUCCESSFULY")


    df=pd.DataFrame(text_dict)

    #converting Image to Bytes

    Image_bytes = io.BytesIO()
    input_img.save(Image_bytes, format="PNG")
    image_data= Image_bytes.getvalue()

    #Creating Dictionary
    data={"IMAGE":[image_data]}
    df_1 = pd.DataFrame(data)
    concat_df = pd.concat([df,df_1],axis= 1)
    st.dataframe(concat_df)

    button_1=st.button("Save", use_container_width= True)
    if button_1:

      mydp = sqlite3.connect("bizcardx.dp")
      cursor = mydp.cursor()

      #table creation

      create_table_query = '''CREATE TABLE IF NOT EXISTS bizcard_details(name varcar(225),
                                                                          designation varchar(225),
                                                                          company_name varchar(225),
                                                                          contact varchar(225),
                                                                          email varchar(225),
                                                                          website text,
                                                                          address text,
                                                                          pincode varchar(225),
                                                                          image text)'''
      cursor.execute(create_table_query)
      mydp.commit()

      #insert query

      insert_query = '''INSERT INTO bizcard_details(name,designation,company_name,contact,email,website,address,pincode,image)
                                                    values(?,?,?,?,?,?,?,?,?)'''




      datas = concat_df.values.tolist()[0]
      cursor.execute(insert_query,datas)
      mydp.commit()

      st.success("SAVED SUCCESSFULLY")

  method = st.radio("Select the Method",["None","Preview","Modify"])

  if method == "None":
    st.write("")

  if method == "Preview":

    mydp = sqlite3.connect("bizcardx.dp")
    cursor = mydp.cursor()
    #select query
    select_query = "SELECT * FROM bizcard_details"
    cursor.execute(select_query)
    table = cursor.fetchall()
    mydp.commit()

    table_df = pd.DataFrame(table, columns=["name","designation","company_name","contact","email",
                                            "website","address","pincode","image"])
    st.dataframe(table_df)

  elif method == "Modify":
    
    mydp = sqlite3.connect("bizcardx.dp")
    cursor = mydp.cursor()
    #select query
    select_query = "SELECT * FROM bizcard_details"
    cursor.execute(select_query)
    table = cursor.fetchall()
    mydp.commit()

    table_df = pd.DataFrame(table, columns=["name","designation","company_name","contact","email",
                                            "website","address","pincode","image"])
    col1,col2 = st.columns(2)
    with col1:

      selected_name = st.selectbox("Select the name",table_df["name"])

    df_3 = table_df[table_df["name"] == selected_name]


    df_4 = df_3.copy()


    col1,col2 = st.columns(2)
    with col1:
      mo_name =st.text_input("name",df_3["name"].unique()[0])
      mo_desig =st.text_input("designation",df_3["designation"].unique()[0])
      mo_com_name =st.text_input("company_name",df_3["company_name"].unique()[0])
      mo_contact =st.text_input("contact",df_3["contact"].unique()[0])
      mo_email =st.text_input("email",df_3["email"].unique()[0])
    
      df_4["name"] = mo_name
      df_4["designation"] = mo_desig
      df_4["company_name"] = mo_com_name
      df_4["contact"] = mo_contact
      df_4["email"] = mo_email


    with col2:
      mo_website =st.text_input("website",df_3["website"].unique()[0])
      mo_address =st.text_input("address",df_3["address"].unique()[0])
      mo_pincode =st.text_input("pincode",df_3["pincode"].unique()[0])
      mo_image =st.text_input("image",df_3["image"].unique()[0])

      df_4["website"] = mo_website
      df_4["address"] = mo_address
      df_4["pincode"] = mo_pincode
      df_4["image"] = mo_image


    st.dataframe(df_4)

    col1,col2 = st.columns(2)
    with col1:
      button_3 = st.button("Modify",use_container_width= True)

    if button_3:
      mydp = sqlite3.connect("bizcardx.dp")
      cursor = mydp.cursor()

      cursor.execute(f"DELETE FROM bizcard_details WHERE NAME = '{selected_name}'")
      mydp.commit()

      insert_query = '''INSERT INTO bizcard_details(name,designation,company_name,contact,email,website,address,pincode,image)
                                                    values(?,?,?,?,?,?,?,?,?)'''




      datas = df_4.values.tolist()[0]
      cursor.execute(insert_query,datas)
      mydp.commit()

      st.success("MODIFIED SUCCESSFULLY")




   







elif select == "Delete":
  mydp = sqlite3.connect("bizcardx.dp")
  cursor = mydp.cursor()

  col1,col2 = st.columns(2)
  with col1:
    select_query = "SELECT name FROM bizcard_details"
    cursor.execute(select_query)
    table1 = cursor.fetchall()
    mydp.commit()

    names =[]
    for i in table1:
      names.append(i[0])
    
    name_select = st.selectbox("Select the name", names)


  with col2:
    select_query = f"SELECT designation FROM bizcard_details WHERE name = '{name_select}'"
    cursor.execute(select_query)
    table2 = cursor.fetchall()
    mydp.commit()

    designation =[]
    for j in table2:
      designation.append(j[0])
    
    designation_select = st.selectbox("Select the designation", designation)

  if name_select and designation_select:
    col1,col2,col3 = st.columns(3)

  with col1:
    st.write(f"Selected Name : {name_select}")
    st.write("")
    st.write("")
    st.write("")
    st.write(f"Select_Designation : {designation_select}")

  with col2:
    st.write("")
    st.write("")
    st.write("")
    st.write("")
    

    remove = st.button("Delete", use_container_width= True)
    if remove:
      cursor.execute(f"DELETE FROM bizcard_details WHERE name = '{name_select}' AND designation = '{designation_select}'")

      mydp.commit()

      st.warning("DELETED")






