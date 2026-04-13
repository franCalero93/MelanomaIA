package com.melanoma.app.presentation.view

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dagger.hilt.android.AndroidEntryPoint
import com.melanoma.app.presentation.theme.MelanomaAppTheme

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MelanomaAppTheme {
                MainApp()
            }
        }
    }
}

enum class AppScreen {
    LOGIN, CONSENT, DASHBOARD, DIAGNOSTIC
}

@Composable
fun MainApp() {
    var currentScreen by remember { mutableStateOf(AppScreen.LOGIN) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = Color(0xFFF0F4F8)
    ) {
        when (currentScreen) {
            AppScreen.LOGIN -> LoginScreen(onLoginSuccess = { currentScreen = AppScreen.CONSENT })
            AppScreen.CONSENT -> ConsentScreen(
                onAccept = { currentScreen = AppScreen.DASHBOARD },
                onBack = { currentScreen = AppScreen.LOGIN }
            )
            AppScreen.DASHBOARD -> DashboardScreen(
                onNavigateToDiagnostic = { currentScreen = AppScreen.DIAGNOSTIC },
                onLogout = { currentScreen = AppScreen.LOGIN }
            )
            AppScreen.DIAGNOSTIC -> DiagnosticScreen(
                onBack = { currentScreen = AppScreen.DASHBOARD },
                onLogout = { currentScreen = AppScreen.LOGIN }
            )
        }
    }
}

// Credenciales de prueba (eliminar cuando se conecte el backend real)
private const val DEMO_USER = "TECNICO"
private const val DEMO_PASS = "melanoma2026"

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(onLoginSuccess: () -> Unit) {
    var username by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var loginError by remember { mutableStateOf(false) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Card(
            modifier = Modifier.fillMaxWidth(0.9f),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = Color.White)
        ) {
            Column(
                modifier = Modifier.padding(24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = "Iniciar Sesión",
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF002b45),
                    modifier = Modifier.padding(bottom = 24.dp)
                )

                OutlinedTextField(
                    value = username,
                    onValueChange = {
                        username = it
                        loginError = false
                    },
                    label = { Text("Usuario") },
                    placeholder = { Text("TECNICO") },
                    isError = loginError,
                    modifier = Modifier.fillMaxWidth()
                )

                Spacer(modifier = Modifier.height(16.dp))

                OutlinedTextField(
                    value = password,
                    onValueChange = {
                        password = it
                        loginError = false
                    },
                    label = { Text("Contraseña") },
                    visualTransformation = PasswordVisualTransformation(),
                    isError = loginError,
                    modifier = Modifier.fillMaxWidth()
                )

                // Mensaje de error
                if (loginError) {
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "Usuario o contraseña incorrectos",
                        color = Color(0xFFD32F2F),
                        fontSize = 13.sp,
                        textAlign = TextAlign.Center
                    )
                }

                Spacer(modifier = Modifier.height(24.dp))

                Button(
                    onClick = {
                        val isUserCorrect = username.trim().equals(DEMO_USER, ignoreCase = true)
                        val isPassCorrect = password.trim() == DEMO_PASS
                        
                        if (isUserCorrect && isPassCorrect) {
                            loginError = false
                            onLoginSuccess()
                        } else {
                            loginError = true
                        }
                    },
                    modifier = Modifier.fillMaxWidth().height(50.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6))
                ) {
                    Text("Iniciar", fontSize = 16.sp)
                }

                Spacer(modifier = Modifier.height(16.dp))

                Text(
                    text = "¿Olvidó su contraseña?",
                    color = Color(0xFF0077b6),
                    fontSize = 14.sp,
                    modifier = Modifier.clickable { /* Mostrar diálogo de recuperación */ }
                )
            }
        }

        Spacer(modifier = Modifier.height(20.dp))

        // Pista de credenciales de prueba — eliminar en producción
        Card(
            modifier = Modifier.fillMaxWidth(0.9f),
            shape = RoundedCornerShape(8.dp),
            colors = CardDefaults.cardColors(containerColor = Color(0xFFFFF8E1))
        ) {
            Column(modifier = Modifier.padding(12.dp)) {
                Text(
                    text = "🔑 Credenciales de prueba",
                    fontWeight = FontWeight.Bold,
                    fontSize = 12.sp,
                    color = Color(0xFF795548)
                )
                Spacer(modifier = Modifier.height(4.dp))
                Text(text = "Usuario: TECNICO", fontSize = 12.sp, color = Color(0xFF5D4037))
                Text(text = "Contraseña: melanoma2026", fontSize = 12.sp, color = Color(0xFF5D4037))
            }
        }

        Spacer(modifier = Modifier.height(24.dp))
        Text(
            text = "© 2026 Proyecto Melanoma | Versión 1.0.2",
            fontSize = 12.sp,
            color = Color.Gray
        )
    }
}

// ─── Consentimiento Informado ────────────────────────────────────────────────

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ConsentScreen(onAccept: () -> Unit, onBack: () -> Unit) {
    val scrollState = rememberScrollState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Text(
                        text = "Consentimiento Informado",
                        fontWeight = FontWeight.Bold,
                        fontSize = 18.sp
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                            contentDescription = "Volver al inicio",
                            tint = Color(0xFF0077b6)
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = Color(0xFF002b45),
                    titleContentColor = Color.White,
                    navigationIconContentColor = Color(0xFF90caf9)
                )
            )
        },
        bottomBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        Brush.verticalGradient(
                            listOf(Color(0xFF002b45), Color(0xFF003a5c))
                        )
                    )
                    .padding(horizontal = 24.dp, vertical = 12.dp)
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Button(
                        onClick = onAccept,
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(52.dp),
                        shape = RoundedCornerShape(14.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = Color(0xFF0077b6)
                        )
                    ) {
                        Text(
                            text = "Acepto y Comprendo",
                            fontSize = 16.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "© 2026 Proyecto Melanoma | Versión 1.0.2",
                        fontSize = 11.sp,
                        color = Color(0xFF90caf9),
                        textAlign = TextAlign.Center
                    )
                }
            }
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(scrollState)
                .padding(horizontal = 16.dp, vertical = 20.dp)
        ) {
            // Intro
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = Color(0xFFE3F2FD))
            ) {
                Text(
                    text = "Por favor, lea atentamente el siguiente consentimiento informado antes de utilizar la herramienta de diagnóstico.",
                    modifier = Modifier.padding(16.dp),
                    fontSize = 14.sp,
                    color = Color(0xFF002b45),
                    lineHeight = 22.sp
                )
            }

            Spacer(modifier = Modifier.height(20.dp))

            // Sección 1
            ConsentSection(
                number = "1",
                title = "Naturaleza de la Herramienta",
                body = buildAnnotatedString {
                    append("Esta aplicación utiliza Inteligencia Artificial para analizar imágenes de lesiones cutáneas. Es una herramienta de ")
                    withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append("apoyo") }
                    append(" y NO sustituye el diagnóstico de un profesional médico.")
                }
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Sección 2
            ConsentSection(
                number = "2",
                title = "Privacidad de los Datos",
                body = buildAnnotatedString {
                    append("Las imágenes subidas serán procesadas para el análisis. Nos comprometemos a proteger su privacidad de acuerdo con la normativa vigente de protección de datos.")
                }
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Sección 3
            ConsentSection(
                number = "3",
                title = "Limitaciones",
                body = buildAnnotatedString {
                    append("El algoritmo puede cometer errores. Ante cualquier duda o síntoma preocupante, consulte siempre con un dermatólogo.")
                }
            )

            Spacer(modifier = Modifier.height(8.dp))
        }
    }
}

@Composable
fun ConsentSection(
    number: String,
    title: String,
    body: androidx.compose.ui.text.AnnotatedString
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.Top
        ) {
            // Número de sección
            Box(
                modifier = Modifier
                    .size(36.dp)
                    .background(
                        color = Color(0xFF0077b6),
                        shape = RoundedCornerShape(8.dp)
                    ),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = number,
                    color = Color.White,
                    fontWeight = FontWeight.Bold,
                    fontSize = 16.sp
                )
            }

            Spacer(modifier = Modifier.width(12.dp))

            Column {
                Text(
                    text = title,
                    fontWeight = FontWeight.Bold,
                    fontSize = 15.sp,
                    color = Color(0xFF002b45)
                )
                Spacer(modifier = Modifier.height(6.dp))
                Text(
                    text = body,
                    fontSize = 14.sp,
                    color = Color(0xFF374151),
                    lineHeight = 22.sp
                )
            }
        }
    }
}

// ─── Dashboard ───────────────────────────────────────────────────────────────

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DashboardScreen(onNavigateToDiagnostic: () -> Unit, onLogout: () -> Unit) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Dashboard") },
                actions = {
                    TextButton(onClick = onLogout) {
                        Text("Cerrar Sesión", color = Color.Red)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Bienvenido",
                fontSize = 28.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF002b45)
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = "Selecciona un servicio desde el menú.",
                textAlign = TextAlign.Center,
                color = Color.DarkGray
            )

            Spacer(modifier = Modifier.height(32.dp))

            Button(
                onClick = onNavigateToDiagnostic,
                modifier = Modifier.fillMaxWidth().height(60.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6))
            ) {
                Text("Diagnóstico del lunar", fontSize = 18.sp)
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            OutlinedButton(
                onClick = { /* Ir a historial */ },
                modifier = Modifier.fillMaxWidth().height(60.dp)
            ) {
                Text("Historial de Diagnósticos", fontSize = 18.sp, color = Color(0xFF002b45))
            }

            Spacer(modifier = Modifier.height(16.dp))

            OutlinedButton(
                onClick = { /* Ir a datos personales */ },
                modifier = Modifier.fillMaxWidth().height(60.dp)
            ) {
                Text("Mis datos y contraseña", fontSize = 18.sp, color = Color(0xFF002b45))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosticScreen(onBack: () -> Unit, onLogout: () -> Unit) {
    var imageUri by remember { mutableStateOf<android.net.Uri?>(null) }
    val galleryLauncher = androidx.activity.compose.rememberLauncherForActivityResult(
        contract = androidx.activity.result.contract.ActivityResultContracts.GetContent()
    ) { uri: android.net.Uri? ->
        imageUri = uri
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Diagnóstico del Lunar") },
                navigationIcon = {
                    TextButton(onClick = onBack) {
                        Text("< Volver", color = Color(0xFF0077b6))
                    }
                },
                actions = {
                    TextButton(onClick = onLogout) {
                        Text("Cerrar", color = Color.Red)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Analiza una imagen",
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF002b45)
            )
            
            Spacer(modifier = Modifier.height(24.dp))
            
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(200.dp)
                    .border(2.dp, Color.LightGray, RoundedCornerShape(12.dp))
                    .background(Color(0xFFFAFAFA)),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    if (imageUri != null) {
                        Text("✅ Imagen seleccionada", color = Color(0xFF388E3C), fontWeight = FontWeight.Bold)
                        Spacer(modifier = Modifier.height(8.dp))
                        Text("Lista para analizar", color = Color.Gray, fontSize = 12.sp)
                        Spacer(modifier = Modifier.height(16.dp))
                        Button(
                            onClick = { galleryLauncher.launch("image/*") },
                            colors = ButtonDefaults.buttonColors(containerColor = Color.LightGray)
                        ) {
                            Text("Cambiar Imagen", color = Color.Black)
                        }
                    } else {
                        Text("Selecciona una foto de tu galería", color = Color.Gray)
                        Spacer(modifier = Modifier.height(16.dp))
                        Button(
                            onClick = { galleryLauncher.launch("image/*") },
                            colors = ButtonDefaults.buttonColors(containerColor = Color.LightGray)
                        ) {
                            Text("Buscar Imagen", color = Color.Black)
                        }
                    }
                }
            }
            
            Spacer(modifier = Modifier.height(32.dp))
            
            Button(
                onClick = { /* Llamada a la API de predicción usando imageUri */ },
                modifier = Modifier.fillMaxWidth().height(50.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6))
            ) {
                Text("Predecir", fontSize = 18.sp)
            }
        }
    }
}