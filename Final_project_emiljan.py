import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.set_page_config(layout="wide")

s_error = False
error = False
if "saved_tables" not in st.session_state:
    st.session_state.save_t = {} 
st.title("Histogram Data Management")
st.caption("This site allows the user to input data with two columns, a value and frequency, to graph the data and plot distribution curves.")

tabs1, tabs2= st.tabs(["Input Data", "Data Management"])

#DATA INPUT
with tabs1:
    options = ["CSV File", "Manual Table Input"]
    choice = st.pills("Data Input Method", options, selection_mode ="single")

    df = None

#two options for input data
    if choice == "CSV File":
        file = st.file_uploader("Upload a CSV to Input Data", type = 'csv')
        error = True
        if file is not None:
            file.seek(0)
       #makes a pointer at the start
            df = pd.read_csv(file)
            try:
                if len(df.columns) == 2:
                    df.columns = ['x', 'Frequency']
                    st.badge("Success")
                    st.dataframe(df)
                
                    df["x"] = pd.to_numeric(df["x"], errors="coerce")
                    df["Frequency"] = pd.to_numeric(df["Frequency"], errors="coerce")
                    df.dropna(subset=["x", "Frequency"])
                    df = df[df["Frequency"] > 0]
                    # convert strings to numbers
                    df["Frequency"] = df["Frequency"].astype(int)
                    error = False
            except:
                st.warning("Input file with two columns")
                error = True
        
    if choice == "Manual Table Input":
        error = True
        try:
            df = st.data_editor(
                pd.DataFrame({"x":[], "Frequency":[]}),
                num_rows = "dynamic",
                key= "Manual Table",
            )
            df_filled = df.fillna(0, inplace = True)
            st.text('Note: All values of None in the dataset are automatically replaced with zero')
            error = False
        except:
            error = True
        #overwrite first table
        
        
    #if not isinstance(df, pd.DataFrame) or df.empty or df is None or df["x"].count() < 2:
       # st.warning("Please Input at least two rows of data")
   
    try:
        data = df.copy()
        sel_data1 = np.repeat(df["x"], df["Frequency"])
        error = False
    except:
        try:
            if len(df.columns) == 2:
                if ((df['Frequency'].fillna(0) == 0). all()):
                    st.warning("You must input at least one non zero frequency value")
                    error = True
                else:
                    error = True
                    st.warning("Please input at least two rows of data")
        except:
            error = True
    
#DATA MANAGING       
with tabs2:
    cols1, cols2 = st.columns(2)
    cont_main = st.container()
    
    with cont_main:
        cols_m1, cols_m2 = st.columns(2)
  
    with cols1:
       
        st.subheader("Fitting Options")
    with cols_m1:
        from scipy.stats import norm, beta, expon, uniform, alpha, beta, cauchy, gamma, invgauss, hypsecant, erlang
        option_dist = {
            "Normal" : norm, 
            "Uniform" : uniform, 
            "Exponential": expon,
            "Alpha" : alpha,
            "Beta" : beta,
            "Cauchy" : cauchy,
            "Gamma" : gamma,
            "Inverse Normal" : invgauss,
            "Hyperbolic Secant" : hypsecant,
            "Erlang" : erlang
            }
      
            
        dist = st.selectbox("Select a Fitting Dirstribution", list(option_dist.keys()), key = "opt4")
        dist = option_dist[dist]
        
        st.text("")
        
        #if isinstance(df, pd.DataFrame) and not df.empty and df is not None and df["x"].count() >= 2 and not ((df["Frequency"].fillna(0) == 0). all()) and "x" in df.columns and "Frequency" in df.columns:
        try: 
            full_data = np.repeat(df["x"], df["Frequency"])
            error = False
        except:
            full_data = None
            error = True
        #Mean Slider
        #standard deviation
       
        cont3 = st.container(border = True)
        with cont3:
            try:
                if error == False:
                    actual_mean = np.mean(full_data)
                    k = 2
                    std_value = np.std(full_data, ddof=1)
                    mean = st.slider("Edit Mean", actual_mean - k*std_value , actual_mean + k*std_value, value = actual_mean)
            
                    if std_value != 0:
                
                        std = st.slider("Edit Standard Deviation", std_value*0.9/3, std_value*1.1*3, value = std_value)
            except:
                pass
    with st.sidebar:
        st.write("Graphing Features")
        bar_colour = st.sidebar.selectbox(
            "Graph Bar Colour",
            ("light blue", "red", "orange", "yellow","green","light green", "blue", "purple", "black", "grey","light grey","white")
            )
        bar_colour = bar_colour.replace(" ","")
        
        line_colour = st.sidebar.selectbox(
            "Fitting Line Colour",
            ("red", "orange", "yellow","green","light green", "blue", "light blue", "purple", "black", "grey","light grey", "white")
            )
        line_colour= line_colour.replace(" ","")
        
        edgecolour = st.sidebar.selectbox(
                "Bar Outline Colour",
                ( "black", "red", "orange", "yellow","green","light green", "blue", "light blue", "purple", "grey", "light grey", "white")
                )
        edgecolour = edgecolour.replace(" ","")
    with cols2:
        st.subheader("Graph")
    with cols_m2:
        if error == True or not isinstance(df, pd.DataFrame) or df.empty or df is None or df["x"].count() < 2:
            st.warning("Please input at least two rows of data")
        elif ((df["Frequency"].fillna(0) == 0). all()):
            st.warning("You must input at least two non zero frequency values")
        elif full_data is None:
            full_data = False
        else:
            try:
                
                
                st.caption("Check out the sidebar to customize the colours of your graph!")
                
                df["x"] = pd.to_numeric(df["x"], errors="coerce")
                df["Frequency"] = pd.to_numeric(df["Frequency"], errors="coerce")
                df = df.dropna(subset=["x", "Frequency"])
                
                df = df[df["Frequency"] > 0]
                # convert strings to numbers
                df["Frequency"] = df["Frequency"].astype(int)
                full_data = np.repeat(df["x"], df["Frequency"])
                
                with cont3:
                    try:
                        new_bins = st.slider("Edit Number of Bins", 1, len(df["x"]), value=int(len(df["x"]) ** 0.5))
                    except:
                        pass
                params = dist.fit(full_data)
                # calls the function instread of the string 
                
                bin_edges = np.linspace(df["x"].min(), df["x"].max(), new_bins + 1)
                #SCALES TO THE CURVE
                
                fig, ax = plt.subplots()
                ax.set_ylabel('Frequency')
        
                counts, bins, _ = ax.hist(full_data, bins= bin_edges, color = bar_colour, edgecolor = edgecolour, density=False);
                bin_width = bins[1] - bins[0]
                bin_centers = (bins[:-1] + bins[1:]) / 2
                #compares bins to curve
                
                x = np.linspace(min(full_data), max(full_data), 500)
                #THIS takes range for the curve
                fit = dist.pdf(x, loc = mean, scale = std)
                scaled_pdf = fit * len(full_data) * np.mean(np.diff(bins))
                #gives y values of curve 
                
                ax.plot(x, scaled_pdf, line_colour, linewidth=2)
            
                st.pyplot(fig)
                st.text("")
            except:
                st.warning("This fitting option is not compatible with the data")
       
        with tabs2:
            cont_data = st.container(border = True)
            
            with cont_data:
                st.subheader("Fitting Statistics")
                cols_n, cols_o = st.columns(2)
                with cols_o:
                    try:
                        st.write("Original Mean:", actual_mean) 
                        st.write("Original Standard Deviation:", std_value)
                    except:
                        pass
            try: 
                
                bin_centers = (bins[:-1] + bins[1:]) / 2
                bin_width = np.mean(np.diff(bins))
                
                predicted_pdf = dist.pdf(bin_centers, loc=actual_mean, scale=std_value)
                predicted_counts = predicted_pdf * len(full_data) * bin_width
                
                mae_original = np.mean(np.abs(counts - predicted_counts))

                with cols_o:  
                    st.write("Original Mean Absolute Error of Curve:", mae_original)
                  
            except:
                s_error = True

#NEW ABS ERROR         
    with cols1:
       
        try:
            pred_fitted = dist.pdf(bin_centers, loc=mean, scale=std)

# 2. Scale PDF to histogram height
            pred_fitted_scaled = pred_fitted * len(full_data) * bin_width

# 3. MAE for fitted curve
            mae_new = np.mean(np.abs(counts - pred_fitted_scaled))
            st.text("")
           
            with cols_n:
                st.write("Mean Absolute Error of Fitted Curve:", mae_new)
                st.caption("Note: The closer to zero, the better the fit")   
        except:
            s_error= True
                    
           
    with tabs2:     
        if s_error == False:
            if mae_new < mae_original:
                with cols_m1:
                    st.success("The edited fit has a smaller mean absolute error than the original!")
         
            
