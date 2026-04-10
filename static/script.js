
const API_URL = '';

function requireAuth() {
    const token = localStorage.getItem('token');
    if (!token) {
        window.location.href = 'index.html';
    }
}

function authHeaders() {
    const token = localStorage.getItem('token');
    return token ? { 'Authorization': `Bearer ${token}` } : {};
}

async function fetchWithAuth(url, options = {}) {
    const token = localStorage.getItem('token');
    
    const headers = {
        ...options.headers,
        ...(token ? { 'Authorization': `Bearer ${token}` } : {})
    };
    
    let response = await fetch(url, { ...options, headers });
    
    if (response.status === 401) {
        console.log('Token expirado, intentando refresh...');
        
        const refreshResponse = await fetch(`${API_URL}/auth/refresh`, {
            method: 'POST'
        });
        
        if (refreshResponse.ok) {
            const data = await refreshResponse.json();
            localStorage.setItem('token', data.access_token);
            console.log('Token renovado, reintentando petición...');
            
            const newHeaders = {
                ...options.headers,
                'Authorization': `Bearer ${data.access_token}`
            };
            
            response = await fetch(url, { ...options, headers: newHeaders });
        } else {
            console.log('Refresh falló, redirigiendo a login');
            localStorage.removeItem('token');
            window.location.href = 'index.html';
        }
    }
    
    return response;
}

document.addEventListener('DOMContentLoaded', () => {
    // --- Auth Functions ---
    let currentUser = null;

    // Functions moved outside: requireAuth, authHeaders, fetchWithAuth

    async function register(email, username, password) {
        const submitBtn = document.getElementById('submitBtn');
        
        submitBtn.textContent = "Cargando...";
        submitBtn.disabled = true;
        
        try {
            const formData = new FormData();
            formData.append("email", email);
            formData.append("username", username);
            formData.append("password", password);
            
            const response = await fetch(`${API_URL}/register`, {
                method: "POST",
                body: formData
            });
            
            if (response.ok) {
                alert("Registro exitoso. Ahora puedes iniciar sesion.");
                window.location.href = "index.html";
            } else {
                const error = await response.json();
                alert("Error: " + error.detail);
            }
        } catch (error) {
            alert("Error de conexion");
        } finally {
            submitBtn.textContent = "Registrarse";
            submitBtn.disabled = false;
        }
    }

    async function login(email, password) {
        const submitBtn = document.getElementById('submitBtn');
        
        submitBtn.textContent = "Cargando...";
        submitBtn.disabled = true;
        
        try {
            const response = await fetch(`${API_URL}/login`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password })
            });
            
            if (response.ok) {
                const data = await response.json();
                localStorage.setItem("token", data.access_token);
                localStorage.setItem("user_id", data.user_id);
                
                window.location.href = "Consentimiento.html";
            } else {
                alert("Email o contraseña incorrectos");
            }
        } catch (error) {
            alert("Error de conexion");
        } finally {
            submitBtn.textContent = "Iniciar Sesion";
            submitBtn.disabled = false;
        }
    }

    // --- Main Application Logic ---

    // Image Upload and Prediction
    const imageInput = document.getElementById('imageInput');
    const uploadArea = document.getElementById('uploadArea');
    const browseBtn = document.querySelector('.browse-btn');
    const preview = document.getElementById('preview');
    const predictBtn = document.getElementById('predictBtn');
    const result = document.getElementById('result');

    if (browseBtn) {
        browseBtn.addEventListener('click', () => imageInput.click());
    }

    if (imageInput) {
        imageInput.addEventListener('change', (e) => {
            const file = e.target.files[0];
            if (file) displayImage(file);
        });
    }

    if (uploadArea) {
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            const file = e.dataTransfer.files[0];
            if (file && file.type.startsWith('image/')) {
                displayImage(file);
                imageInput.files = e.dataTransfer.files;
            } else {
                alert('Por favor, arrastra una imagen válida.');
            }
        });
    }

    function displayImage(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            preview.innerHTML = `<img src="${e.target.result}" alt="Vista previa">`;
        };
        reader.readAsDataURL(file);
    }

    if (predictBtn) {
        predictBtn.addEventListener('click', async () => {
            const file = imageInput.files[0];
            if (!file) {
                alert('Por favor, selecciona o arrastra una imagen.');
                return;
            }

            const formData = new FormData();
            formData.append('file', file);

            try {
                console.log('Enviando solicitud de predicción...');
                const response = await fetchWithAuth(`${API_URL}/predict`, {
                    method: 'POST',
                    body: formData
                });

                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`Error ${response.status}: ${errorText}`);
                }

                const data = await response.json();
                lastPredictedCaseId = data.case_id;
                
                // Análisis de riesgo: Si es Maligno O si tiene >20% de probabilidad de algún tipo Maligno
                let isHighRisk = false;
                if (data.type === 'Maligno') {
                    isHighRisk = true;
                } else {
                    for (const [key, value] of Object.entries(data.probabilities)) {
                        if (key.includes('Maligno') && value >= 20) {
                            isHighRisk = true;
                            break;
                        }
                    }
                }

                const alertClass = isHighRisk ? 'alert-error' : 'alert-success';
                const alertTitle = isHighRisk
                    ? '⚠️ ¡Atención! Riesgo Detectado'
                    : '✅ Resultado Benigno';

                const recommendationHtml = isHighRisk
                    ? '<p style="margin-top: 10px; font-weight: bold; border-top: 1px solid rgba(255,255,255,0.3); padding-top: 10px;">Acción Recomendada: Derivación a Dermatología</p>'
                    : '';

                result.innerHTML = `
                    <div class="${alertClass}" style="padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                        <h2 style="color: white; margin-top: 0;">${alertTitle}</h2>
                        <p style="font-size: 1.2em; margin-bottom: 0;">
                            Predicción: <strong>${data.prediction}</strong> (${data.type})
                        </p>
                        ${recommendationHtml}
                    </div>
                    
                    <h3>Detalle de Probabilidades:</h3>
                    <ul>
                        ${Object.entries(data.probabilities).map(([key, value]) => {
                    // Resaltar en rojo si es una probabilidad maligna alta
                    const isRiskLine = key.includes('Maligno') && value >= 20;
                    const style = isRiskLine ? 'color: var(--color-peligro); font-weight: bold;' : '';
                    return `<li style="${style}">${key}: ${value.toFixed(2)}%</li>`;
                }).join('')}
                    </ul>
                    
                    <div class="disclaimer-box" style="background: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin-top: 15px; font-size: 0.9em;">
                        <strong>Aviso:</strong> Este resultado es generado por inteligencia artificial y NO constituye un diagnóstico médico definitivo. 
                        Por favor, consulte con un profesional de la salud.
                    </div>
                `;
                
                const reportButton = document.getElementById('reportButton');
                if (reportButton) {
                    reportButton.style.display = 'block';
                    reportButton.innerHTML = `
                        <button class="btn btn-primary" onclick="downloadReport(${lastPredictedCaseId})" style="width: 100%;">
                            Descargar Informe PDF
                        </button>
                    `;
                }
            } catch (error) {
                console.error('Error al realizar la predicción:', error);
                result.innerHTML = `<p>Error: ${error.message}</p>`;
            }
        });
    }

    // Load History
    async function loadHistory() {
        const historyList = document.getElementById('historyList');
        if (!historyList) return;

        try {
            console.log('Cargando historial...');
            const response = await fetchWithAuth(`${API_URL}/predictions`);

            if (!response.ok) throw new Error('Error al cargar el historial');

            const predictions = await response.json();
            
            if (!predictions || predictions.length === 0) {
                historyList.innerHTML = '<p style="text-align:center; color:#666; padding:20px;">No hay diagnósticos guardados. Realiza tu primer diagnóstico.</p>';
                return;
            }
            
            historyList.innerHTML = predictions.map(pred => {
                let isHighRisk = false;
                if (pred.type === 'Maligno') {
                    isHighRisk = true;
                } else {
                    for (const [key, value] of Object.entries(pred.probabilities)) {
                        if (key.includes('Maligno') && value >= 20) {
                            isHighRisk = true;
                            break;
                        }
                    }
                }
                const statusClass = isHighRisk ? 'danger' : 'success';
                const recommendation = isHighRisk
                    ? '<p style="color: var(--color-peligro); font-weight: bold;">Acción Recomendada: Derivación a Dermatología</p>'
                    : '';

                return `
                <div class="prediction-item ${statusClass}">
                    <img src="${pred.image_path}" alt="Imagen subida">
                    <p><strong>Usuario:</strong> ${pred.user_name}</p>
                    <p><strong>Predicción:</strong> ${pred.prediction} (${pred.type})</p>
                    ${recommendation}
                    <p><strong>Fecha:</strong> ${new Date(pred.created_at).toLocaleString()}</p>
                    ${pred.report_created_at ? `<p><strong>Informe generado:</strong> ${new Date(pred.report_created_at).toLocaleString('es-ES', { timeZone: 'Europe/Madrid' })}</p>` : ''}
                    <p><strong>Probabilidades:</strong></p>
                    <ul>
                        ${Object.entries(pred.probabilities).map(([key, value]) => {
                    const isRiskLine = key.includes('Maligno') && value >= 20;
                    const style = isRiskLine ? 'color: var(--color-peligro); font-weight: bold;' : '';
                    return `<li style="${style}">${key}: ${value.toFixed(2)}%</li>`
                }).join('')}
                    </ul>
                    <button class="btn btn-primary" onclick="downloadReport(${pred.case_id})" style="margin-top: 10px; margin-right: 10px;">
                        Descargar Informe PDF
                    </button>
                    ${pred.has_report ? `<button class="btn" onclick="viewReport(${pred.case_id})" style="margin-top: 10px; background-color: #00a89c; color: white;">
                        Ver Informe Guardado
                    </button>` : ''}
                </div>
            `}).join('');
        } catch (error) {
            historyList.innerHTML = `<p>Error al cargar el historial: ${error.message}</p>`;
        }
    }

    // Load Profile
    async function loadProfile() {
        const profileForm = document.getElementById('profileForm');
        if (!profileForm) return;

        try {
            const response = await fetchWithAuth(`${API_URL}/profile`);

            if (!response.ok) throw new Error('Error al cargar el perfil');

            const profile = await response.json();



            document.getElementById('edad').value = profile.edad || '';
            document.getElementById('antecedentes').value = profile.antecedentes || '';
            document.getElementById('profesion').value = profile.profesion || '';
            document.getElementById('cp').value = profile.cp || '';
            if (document.getElementById('newWeight')) {
                document.getElementById('newWeight').value = profile.weight || '';
            }
        } catch (error) {
            console.error('Error al cargar el perfil:', error);
        }
    }

    // Update Profile
    const profileForm = document.getElementById('profileForm');
    if (profileForm) {
        // Clear errors on input
        profileForm.querySelectorAll(".input-base").forEach(input => {
            input.addEventListener("input", () => {
                input.classList.remove("error");
                const errorMsg = input.nextElementSibling;
                if (errorMsg && errorMsg.classList.contains("error-msg")) {
                    errorMsg.textContent = "";
                    errorMsg.style.display = "none";
                }
            });
            // For select elements, 'change' is better/safer than 'input' sometimes, but 'input' usually works.
            input.addEventListener("change", () => {
                input.classList.remove("error");
                const errorMsg = input.nextElementSibling;
                if (errorMsg && errorMsg.classList.contains("error-msg")) {
                    errorMsg.textContent = "";
                    errorMsg.style.display = "none";
                }
            });
        });

        profileForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Validation
            let isValid = true;
            // Fields required by user: edad, antecedentes, cp
            const requiredIds = ['edad', 'antecedentes', 'profesion', 'cp'];

            requiredIds.forEach(id => {
                const input = document.getElementById(id);
                if (input) {
                    const errorMsg = input.nextElementSibling;

                    // Check if value is empty
                    if (!input.value.trim()) {
                        input.classList.add("error");
                        if (errorMsg && errorMsg.classList.contains("error-msg")) {
                            errorMsg.textContent = "Este campo es obligatorio";
                            errorMsg.style.display = "block";
                        }
                        isValid = false;
                    } else {
                        // Clear error if valid (just in case)
                        input.classList.remove("error");
                        if (errorMsg && errorMsg.classList.contains("error-msg")) {
                            errorMsg.textContent = "";
                            errorMsg.style.display = "none";
                        }
                    }
                }
            });

            if (!isValid) {
                // Stop submission if validation fails
                return;
            }

            const profileData = {
                edad: document.getElementById('edad').value || null,
                antecedentes: document.getElementById('antecedentes').value || null,
                profesion: document.getElementById('profesion').value || null,
                cp: document.getElementById('cp').value || null
            };

            try {
                const response = await fetchWithAuth(`${API_URL}/profile`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(profileData)
                });

                if (!response.ok) throw new Error('Error al actualizar el perfil');

                const data = await response.json();
                alert(data.message);
                // PASO 3: Redirect to Diagnostico (Index)
                window.location.href = 'diagnostico.html';
            } catch (error) {
                console.error('Error al actualizar el perfil:', error);
                alert(error.message);
            }
        });
    }

    // Update Weight
    const weightForm = document.getElementById('weightForm');
    if (weightForm) {
        weightForm.addEventListener('submit', async (e) => {
            e.preventDefault();

            const weight = parseFloat(document.getElementById('newWeight').value);
            if (isNaN(weight) || weight <= 0) {
                alert('Por favor, ingresa un peso válido.');
                return;
            }

            try {
                const response = await fetchWithAuth(`${API_URL}/profile/weight`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ weight })
                });

                if (!response.ok) throw new Error('Error al actualizar el peso');

                const data = await response.json();
                alert(data.message);
                loadProfile();
            } catch (error) {
                console.error('Error al actualizar el peso:', error);
                alert(error.message);
            }
        });
    }

    // Initial Load
    if (window.location.pathname.includes('historial.html')) {
        loadHistory();
    }
    if (window.location.pathname.includes('perfil-del-usuario.html')) {
        loadProfile();
    }

    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', async () => {
            const token = localStorage.getItem('token');
            if (token) {
                try {
                    await fetchWithAuth(`${API_URL}/logout`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ cleanup: true })
                    });
                } catch (e) {
                    // Ignore errors during logout
                }
            }
            localStorage.removeItem('token');
            localStorage.removeItem('user_id');
            window.location.href = 'index.html';
        });
    }

    // --- Report Download ---
    let lastPredictedCaseId = null;

    async function downloadReport(caseId) {
        try {
            const response = await fetchWithAuth(`${API_URL}/reports/${caseId}/pdf?regenerate=true`);
            if (!response.ok) {
                throw new Error('Error al generar el informe');
            }
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `Informe_Melanoma_${caseId}.pdf`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        } catch (error) {
            console.error('Error al descargar el informe:', error);
            alert('Error al descargar el informe. Por favor, inténtelo de nuevo.');
        }
    }

    window.downloadReport = downloadReport;

    async function viewReport(caseId) {
        try {
            const response = await fetchWithAuth(`${API_URL}/reports/${caseId}/pdf/view`);
            if (!response.ok) {
                const error = await response.json();
                alert(error.detail || 'Error al ver el informe');
                return;
            }
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            window.open(url, '_blank');
        } catch (error) {
            console.error('Error al ver el informe:', error);
            alert('Error al ver el informe. Por favor, inténtelo de nuevo.');
        }
    }

    window.viewReport = viewReport;

    // --- Onboarding Flow ---

    // Login Form Handler
    const loginForm = document.getElementById('loginForm');
    const loginSubmitBtn = document.getElementById('submitBtn');
    if (loginForm && loginSubmitBtn) {
        loginForm.addEventListener('input', () => {
            loginSubmitBtn.disabled = !loginForm.checkValidity();
        });
        
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const password = document.getElementById('password').value;
            await login(email, password);
        });
    }

    // Register Form Handler
    const registerForm = document.getElementById('registerForm');
    const registerSubmitBtn = document.getElementById('submitBtn');
    if (registerForm && registerSubmitBtn) {
        registerForm.addEventListener('input', () => {
            registerSubmitBtn.disabled = !registerForm.checkValidity();
        });
        
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            const confirmPassword = document.getElementById('confirmPassword').value;
            
            if (password !== confirmPassword) {
                alert("Las contrasenas no coinciden");
                return;
            }
            
            await register(email, username, password);
        });
    }
});


