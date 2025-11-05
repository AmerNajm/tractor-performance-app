import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO

# ASABE Typical Values Table
asabe_values = pd.DataFrame({
    "Implement": ["Plow", "Harrow", "Planter"],
    "Speed (km/h)": [6, 8, 5],
    "Width (m)": [2, 4, 3],
    "Field Efficiency (%)": [75, 80, 85]
})

# Calculation Function
def calculate(engine_power_kw, load_factor, hours, svfc, fuel_price, field_area, speed, width, efficiency):
    energy_output = engine_power_kw * load_factor * hours
    fuel_consumption = energy_output * svfc
    fuel_cost = fuel_consumption * fuel_price if fuel_price > 0 else None
    effective_field_capacity = (speed * width * (efficiency / 100)) / 10
    time_required = field_area / effective_field_capacity if effective_field_capacity > 0 else None
    return energy_output, fuel_consumption, fuel_cost, effective_field_capacity, time_required

# Streamlit UI
st.title("🚜 Tractor Performance & Fuel Consumption Estimator")
st.write("Estimate tractor fuel use and field performance based on ASABE guidelines.")

# Instructions
with st.expander("📘 How to Use"):
    st.write("""
    **Inputs:**
    - Engine Power: From tractor manual/spec sheet.
    - Load Factor: 0 (idle) to 1 (full load).
    - SVFC: Default 0.24 L/kWh (ASABE typical).
    - Field Efficiency: Usually 70–85%.
    - Speed & Width: From implement specs.
    
    **Outputs:**
    - Energy Output (kWh)
    - Fuel Consumption (L)
    - Fuel Cost
    - Effective Field Capacity (ha/h)
    - Time Required (h)
    """)

# Example scenarios
example = st.selectbox("Choose Example Scenario", ["Custom", "Plowing 10 ha (100 kW)", "Harrowing 20 ha (75 kW)", "Planting 15 ha (60 kW)"])

# Default values based on scenario
if example == "Plowing 10 ha (100 kW)":
    engine_power_kw, load_factor, hours, svfc, fuel_price, field_area, speed, width, efficiency = 100, 0.8, 8, 0.24, 1.2, 10, 6, 2, 75
elif example == "Harrowing 20 ha (75 kW)":
    engine_power_kw, load_factor, hours, svfc, fuel_price, field_area, speed, width, efficiency = 75, 0.7, 10, 0.24, 1.2, 20, 8, 4, 80
elif example == "Planting 15 ha (60 kW)":
    engine_power_kw, load_factor, hours, svfc, fuel_price, field_area, speed, width, efficiency = 60, 0.6, 12, 0.24, 1.2, 15, 5, 3, 85
else:
    engine_power_kw = st.number_input("Engine Power (kW)", 1.0, 500.0, 100.0)
    load_factor = st.slider("Load Factor (0-1)", 0.0, 1.0, 0.8)
    hours = st.number_input("Hours of Operation", 0.0, 24.0, 8.0)
    svfc = st.number_input("SVFC (L/kWh)", 0.1, 0.5, 0.24)
    fuel_price = st.number_input("Fuel Price (per liter)", 0.0, 5.0, 1.2)
    field_area = st.number_input("Field Area (ha)", 0.0, 100.0, 10.0)
    speed = st.number_input("Speed (km/h)", 1.0, 20.0, 6.0)
    width = st.number_input("Width (m)", 0.5, 10.0, 2.0)
    efficiency = st.number_input("Field Efficiency (%)", 50.0, 100.0, 75.0)

# Calculate
energy_output, fuel_consumption, fuel_cost, effective_field_capacity, time_required = calculate(
    engine_power_kw, load_factor, hours, svfc, fuel_price, field_area, speed, width, efficiency
)

# Display results
st.subheader("Results")
st.write(f"**Energy Output:** {energy_output:.2f} kWh")
st.write(f"**Fuel Consumption:** {fuel_consumption:.2f} L")
st.write(f"**Fuel Cost:** {fuel_cost:.2f} currency units" if fuel_cost else "**Fuel Cost:** N/A")
st.write(f"**Effective Field Capacity:** {effective_field_capacity:.2f} ha/h")
st.write(f"**Time Required:** {time_required:.2f} h")

# Charts
st.subheader("Charts")
load_factors = [i/10 for i in range(1, 11)]
fuel_values = [engine_power_kw * lf * hours * svfc for lf in load_factors]
fig1 = px.line(x=load_factors, y=fuel_values, labels={'x':'Load Factor','y':'Fuel Consumption (L)'}, title="Fuel Consumption vs Load Factor")
st.plotly_chart(fig1)

speeds = list(range(4, 13))
capacity_values = [(s * width * (efficiency / 100)) / 10 for s in speeds]
fig2 = px.bar(x=speeds, y=capacity_values, labels={'x':'Speed (km/h)','y':'Field Capacity (ha/h)'}, title="Field Capacity vs Speed")
st.plotly_chart(fig2)

# ASABE Typical Values Table
st.subheader("ASABE Typical Implement Values")
st.table(asabe_values)

# Download results as Excel
output_df = pd.DataFrame({
    "Engine Power (kW)": [engine_power_kw],
    "Load Factor": [load_factor],
    "Hours": [hours],
    "SVFC (L/kWh)": [svfc],
    "Fuel Price": [fuel_price],
    "Field Area (ha)": [field_area],
    "Speed (km/h)": [speed],
    "Width (m)": [width],
    "Field Efficiency (%)": [efficiency],
    "Energy Output (kWh)": [energy_output],
    "Fuel Consumption (L)": [fuel_consumption],
    "Fuel Cost": [fuel_cost],
    "Effective Field Capacity (ha/h)": [effective_field_capacity],
    "Time Required (h)": [time_required]
})

buffer = BytesIO()
with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
    output_df.to_excel(writer, index=False, sheet_name='Results')
    asabe_values.to_excel(writer, index=False, sheet_name='ASABE Values')
st.download_button(label="Download Results as Excel", data=buffer.getvalue(), file_name="tractor_performance.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")