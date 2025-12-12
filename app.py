import streamlit as st
import xml.etree.ElementTree as ET
import json

# Page config
st.set_page_config(
    page_title="Ruta GPX Converter",
    page_icon="🗺️",
    layout="centered"
)

# Custom CSS matching ruta-mobile colors
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&display=swap');
    
    .stApp {
        font-family: 'DM Sans', sans-serif;
    }
    
    .main-header {
        text-align: center;
        padding: 2rem 0;
    }
    
    .main-header h1 {
        color: #0a7ea4;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .main-header p {
        color: #666666;
        font-size: 1.1rem;
    }
    
    .stats-container {
        background: linear-gradient(135deg, #E8F4F8 0%, #FFFFFF 100%);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid #E0E0E0;
    }
    
    .stat-item {
        display: flex;
        justify-content: space-between;
        padding: 0.5rem 0;
        border-bottom: 1px solid #F0F0F0;
    }
    
    .stat-item:last-child {
        border-bottom: none;
    }
    
    .stat-label {
        color: #666666;
        font-weight: 500;
    }
    
    .stat-value {
        color: #0a7ea4;
        font-weight: 700;
    }
    
    .success-box {
        background: linear-gradient(135deg, #00FF7F20 0%, #E8F4F8 100%);
        border-radius: 12px;
        padding: 1rem;
        border-left: 4px solid #00FF7F;
        margin: 1rem 0;
    }
    
    .stFileUploader > div > div {
        border: 2px dashed #0a7ea4;
        border-radius: 12px;
        background: #E8F4F8;
    }
    
    div[data-testid="stDownloadButton"] > button {
        background: linear-gradient(135deg, #0a7ea4 0%, #087a9e 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
    }
    
    div[data-testid="stDownloadButton"] > button:hover {
        background: linear-gradient(135deg, #087a9e 0%, #066a8a 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(10, 126, 164, 0.3);
    }
    
    .coordinate-preview {
        background: #292929;
        color: #00FF7F;
        border-radius: 8px;
        padding: 1rem;
        font-family: monospace;
        font-size: 0.85rem;
        max-height: 200px;
        overflow-y: auto;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🗺️ GPX to GeoJSON</h1>
    <p>Convierte archivos GPX a formato GeoJSON LineString</p>
</div>
""", unsafe_allow_html=True)

# File uploader
uploaded_file = st.file_uploader(
    "Arrastra o selecciona un archivo GPX",
    type=['gpx'],
    help="Sube un archivo GPX para convertirlo a GeoJSON"
)

if uploaded_file is not None:
    try:
        # Parse GPX file
        tree = ET.parse(uploaded_file)
        root = tree.getroot()
        
        # GPX namespace
        ns = {'gpx': 'http://www.topografix.com/GPX/1/1'}
        
        # Extract coordinates from all track points
        coordinates = []
        for trkpt in root.findall('.//gpx:trkpt', ns):
            lat = float(trkpt.get('lat'))
            lon = float(trkpt.get('lon'))
            coordinates.append([lon, lat])
        
        if not coordinates:
            # Try without namespace (some GPX files don't use it)
            for trkpt in root.findall('.//trkpt'):
                lat = float(trkpt.get('lat'))
                lon = float(trkpt.get('lon'))
                coordinates.append([lon, lat])
        
        if coordinates:
            # Remove duplicate consecutive points
            unique_coords = [coordinates[0]]
            for coord in coordinates[1:]:
                if coord != unique_coords[-1]:
                    unique_coords.append(coord)
            
            # Create GeoJSON LineString
            geojson = {
                "type": "LineString",
                "coordinates": unique_coords
            }
            
            # Convert to JSON string
            geojson_str = json.dumps(geojson, indent=2)
            
            # Success message
            st.markdown("""
            <div class="success-box">
                ✅ <strong>Archivo procesado correctamente</strong>
            </div>
            """, unsafe_allow_html=True)
            
            # Stats
            st.markdown(f"""
            <div class="stats-container">
                <div class="stat-item">
                    <span class="stat-label">📍 Puntos originales</span>
                    <span class="stat-value">{len(coordinates):,}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">✨ Puntos únicos</span>
                    <span class="stat-value">{len(unique_coords):,}</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">🚀 Primer punto</span>
                    <span class="stat-value">[{unique_coords[0][0]:.6f}, {unique_coords[0][1]:.6f}]</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">🏁 Último punto</span>
                    <span class="stat-value">[{unique_coords[-1][0]:.6f}, {unique_coords[-1][1]:.6f}]</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Preview
            with st.expander("👁️ Vista previa del GeoJSON", expanded=False):
                st.code(geojson_str, language="json")
            
            # Download button
            file_name = uploaded_file.name.replace('.gpx', '.json').replace('.GPX', '.json')
            st.download_button(
                label="⬇️ Descargar GeoJSON",
                data=geojson_str,
                file_name=file_name,
                mime="application/json"
            )
        else:
            st.error("❌ No se encontraron puntos de track en el archivo GPX")
            
    except ET.ParseError as e:
        st.error(f"❌ Error al parsear el archivo GPX: {str(e)}")
    except Exception as e:
        st.error(f"❌ Error inesperado: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #888888; font-size: 0.9rem;'>"
    "Hecho con ❤️ para <strong>Ruta Network</strong>"
    "</p>",
    unsafe_allow_html=True
)

