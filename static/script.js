
document.addEventListener('DOMContentLoaded', () => {
    const API_URL = '';
    const TOKEN_KEY = 'melanoma_token';

    function getAuthHeaders(contentType = 'application/json') {
        const token = localStorage.getItem(TOKEN_KEY);
        const headers = {};
        if (contentType) headers['Content-Type'] = contentType;
        if (token) headers['Authorization'] = `Bearer ${token}`;
        return headers;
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
                const response = await fetch(`${API_URL}/predict`, {
                    method: 'POST',
                    headers: getAuthHeaders(null), // null for FormData
                    body: formData
                });

                if (!response.ok) {
                    const errorText = await response.text();
                    throw new Error(`Error ${response.status}: ${errorText}`);
                }

                const data = await response.json();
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
                `;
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
            const response = await fetch(`${API_URL}/predictions`, {
                headers: getAuthHeaders()
            });

            if (!response.ok) throw new Error('Error al cargar el historial');

            const predictions = await response.json();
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
                    <p><strong>Probabilidades:</strong></p>
                    <ul>
                        ${Object.entries(pred.probabilities).map(([key, value]) => {
                    const isRiskLine = key.includes('Maligno') && value >= 20;
                    const style = isRiskLine ? 'color: var(--color-peligro); font-weight: bold;' : '';
                    return `<li style="${style}">${key}: ${value.toFixed(2)}%</li>`
                }).join('')}
                    </ul>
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
            const response = await fetch(`${API_URL}/profile`, {
                headers: getAuthHeaders()
            });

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
                const response = await fetch(`${API_URL}/profile`, {
                    method: 'POST',
                    headers: getAuthHeaders(),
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
                const response = await fetch(`${API_URL}/profile/weight`, {
                    method: 'PATCH',
                    headers: getAuthHeaders(),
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
        logoutBtn.addEventListener('click', () => {
            localStorage.removeItem(TOKEN_KEY);
            window.location.href = 'index.html';
        });
    }

    // --- Onboarding Flow ---

    // Login Form Handler (PASO 1)
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('username').value;
            const password = document.getElementById('password').value;

            try {
                const response = await fetch(`${API_URL}/login`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });

                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Login fallido');
                }

                const data = await response.json();
                localStorage.setItem(TOKEN_KEY, data.access_token);
                window.location.href = 'consentimiento.html';
            } catch (error) {
                alert(error.message);
            }
        });
    }

    // Register Form Handler
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const email = document.getElementById('registerEmail').value;
            const password = document.getElementById('registerPassword').value;
            const fullName = document.getElementById('registerFullName')?.value || email.split('@')[0];

            try {
                const response = await fetch(`${API_URL}/register`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password, full_name: fullName })
                });

                if (!response.ok) {
                    const error = await response.json();
                    throw new Error(error.detail || 'Registro fallido');
                }

                const data = await response.json();
                localStorage.setItem(TOKEN_KEY, data.access_token);
                window.location.href = 'consentimiento.html';
            } catch (error) {
                alert(error.message);
            }
        });
    }
});


