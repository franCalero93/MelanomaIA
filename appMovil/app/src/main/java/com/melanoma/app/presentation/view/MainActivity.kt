package com.melanoma.app.presentation.view

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Visibility
import androidx.compose.material.icons.filled.VisibilityOff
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
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.material3.Checkbox
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import dagger.hilt.android.AndroidEntryPoint
import androidx.lifecycle.viewmodel.compose.viewModel
import com.melanoma.app.presentation.viewmodel.AuthViewModel
import com.melanoma.app.presentation.viewmodel.AuthState
import com.melanoma.app.presentation.viewmodel.ProfileViewModel
import com.melanoma.app.presentation.viewmodel.ProfileState
import com.melanoma.app.presentation.viewmodel.ResultState
import com.melanoma.app.presentation.viewmodel.HistoryViewModel
import com.melanoma.app.presentation.viewmodel.HistoryState
import com.melanoma.app.domain.model.UserProfile
import com.melanoma.app.domain.model.PredictionResult
import com.melanoma.app.domain.model.DiagnosisHistory
import com.melanoma.app.domain.model.ClinicalScreening
import com.melanoma.app.presentation.viewmodel.DiagnosticViewModel
import com.melanoma.app.presentation.viewmodel.PredictionState
import com.melanoma.app.core.utils.UriUtils
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.platform.LocalContext
import com.melanoma.app.presentation.theme.MelanomaAppTheme
import coil.compose.AsyncImage
import androidx.compose.ui.layout.ContentScale
import coil.request.ImageRequest
import androidx.compose.foundation.Image
import androidx.compose.ui.res.painterResource
import com.melanoma.app.R
import com.melanoma.app.BuildConfig
import android.app.DownloadManager
import android.content.Context
import android.net.Uri
import android.os.Environment
import android.widget.Toast
import androidx.compose.material.icons.filled.Download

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
    LOGIN, REGISTER, CONSENT, DASHBOARD, DIAGNOSTIC, HISTORY, PROFILE, RESULT
}

@Composable
fun MainApp(viewModel: AuthViewModel = viewModel()) {
    var currentScreen by remember { mutableStateOf(AppScreen.LOGIN) }
    val authState by viewModel.authState

    // Handle authentication state changes
    LaunchedEffect(authState) {
        if (authState is AuthState.Success) {
            currentScreen = AppScreen.CONSENT
        }
    }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = MaterialTheme.colorScheme.background
    ) {
        when (currentScreen) {
            AppScreen.LOGIN -> LoginScreen(
                viewModel = viewModel,
                onNavigateToRegister = { currentScreen = AppScreen.REGISTER }
            )
            AppScreen.REGISTER -> RegisterScreen(
                viewModel = viewModel,
                onBackToLogin = { currentScreen = AppScreen.LOGIN }
            )
            AppScreen.CONSENT -> ConsentScreen(
                onAccept = { currentScreen = AppScreen.DASHBOARD },
                onBack = { 
                    viewModel.logout()
                    currentScreen = AppScreen.LOGIN 
                }
            )
            AppScreen.DASHBOARD -> DashboardScreen(
                onNavigateToDiagnostic = { currentScreen = AppScreen.DIAGNOSTIC },
                onNavigateToHistory = { currentScreen = AppScreen.HISTORY },
                onNavigateToProfile = { currentScreen = AppScreen.PROFILE },
                onLogout = { 
                    viewModel.logout()
                    currentScreen = AppScreen.LOGIN 
                }
            )
            AppScreen.DIAGNOSTIC -> DiagnosticScreen(
                onBack = { currentScreen = AppScreen.DASHBOARD },
                onPredictionSuccess = { currentScreen = AppScreen.RESULT },
                onLogout = { 
                    viewModel.logout()
                    currentScreen = AppScreen.LOGIN 
                }
            )
            AppScreen.HISTORY -> {
                val diagViewModel: DiagnosticViewModel = viewModel()
                HistoryScreen(
                    onBack = { currentScreen = AppScreen.DASHBOARD },
                    onLogout = { 
                        viewModel.logout()
                        currentScreen = AppScreen.LOGIN 
                    },
                    onItemClick = { diagnosis ->
                        val result = PredictionResult(
                            prediction = diagnosis.result,
                            type = diagnosis.type,
                            probabilities = diagnosis.probabilities,
                            screening = diagnosis.screening ?: ClinicalScreening(
                                score = diagnosis.confidence,
                                flags = emptyList(),
                                action = "Consultar historial anterior.",
                                isHighRisk = false
                            )
                        )
                        diagViewModel.showResult(result)
                        currentScreen = AppScreen.RESULT
                    }
                )
            }
            AppScreen.PROFILE -> ProfileScreen(
                onBack = { currentScreen = AppScreen.DASHBOARD },
                onLogout = { 
                    viewModel.logout()
                    currentScreen = AppScreen.LOGIN 
                }
            )
            AppScreen.RESULT -> {
                val diagnosticViewModel: DiagnosticViewModel = viewModel()
                val predictionState by diagnosticViewModel.predictionState.collectAsState()
                
                if (predictionState is PredictionState.Success) {
                    ResultScreen(
                        result = (predictionState as PredictionState.Success).result,
                        onBack = { 
                            diagnosticViewModel.clearState()
                            currentScreen = AppScreen.DASHBOARD 
                        },
                        onNewScan = {
                            diagnosticViewModel.clearState()
                            currentScreen = AppScreen.DIAGNOSTIC
                        }
                    )
                } else {
                    // Fallback if accessed incorrectly
                    currentScreen = AppScreen.DASHBOARD
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(
    viewModel: AuthViewModel,
    onNavigateToRegister: () -> Unit
) {
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    val authState by viewModel.authState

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
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
        ) {
            Column(
                modifier = Modifier.padding(24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                // Logo en la parte superior (Davante corporativo)
                val isDark = isSystemInDarkTheme()
                val logo = if (isDark) R.drawable.fondo_oscuro else R.drawable.fondo_claro
                Image(
                    painter = painterResource(id = logo),
                    contentDescription = "Logo Davante",
                    modifier = Modifier.size(120.dp).padding(bottom = 16.dp)
                )

                Text(
                    text = "Iniciar Sesión",
                    style = MaterialTheme.typography.titleLarge,
                    color = MaterialTheme.colorScheme.primary,
                    modifier = Modifier.padding(bottom = 24.dp)
                )

                OutlinedTextField(
                    value = email,
                    onValueChange = { email = it },
                    label = { Text("Correo Electrónico") },
                    placeholder = { Text("ejemplo@correo.com") },
                    isError = authState is AuthState.Error,
                    modifier = Modifier.fillMaxWidth()
                )

                Spacer(modifier = Modifier.height(16.dp))

                var passwordVisible by remember { mutableStateOf(false) }

                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Contraseña") },
                    visualTransformation = if (passwordVisible) VisualTransformation.None else PasswordVisualTransformation(),
                    trailingIcon = {
                        val image = if (passwordVisible)
                            Icons.Filled.Visibility
                        else Icons.Filled.VisibilityOff

                        val description = if (passwordVisible) "Ocultar contraseña" else "Mostrar contraseña"

                        IconButton(onClick = { passwordVisible = !passwordVisible }) {
                            Icon(imageVector = image, contentDescription = description, tint = Color(0xFF0077b6))
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    isError = authState is AuthState.Error
                )

                // Mensaje de error
                if (authState is AuthState.Error) {
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = (authState as AuthState.Error).message,
                        color = Color(0xFFD32F2F),
                        fontSize = 13.sp,
                        textAlign = TextAlign.Center
                    )
                }

                Spacer(modifier = Modifier.height(24.dp))

                Button(
                    onClick = { viewModel.login(email, password) },
                    modifier = Modifier.fillMaxWidth().height(50.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.primary),
                    enabled = authState !is AuthState.Loading
                ) {
                    if (authState is AuthState.Loading) {
                        CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                    } else {
                        Text("Iniciar", fontSize = 16.sp)
                    }
                }

                Spacer(modifier = Modifier.height(24.dp))

                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(text = "¿No tienes cuenta? ", fontSize = 14.sp)
                    Text(
                        text = "Regístrate aquí",
                        color = MaterialTheme.colorScheme.primary,
                        fontWeight = FontWeight.Bold,
                        fontSize = 14.sp,
                        modifier = Modifier.clickable { onNavigateToRegister() }
                    )
                }

                Spacer(modifier = Modifier.height(16.dp))

                Text(
                    text = "Acceso de prueba: tecnico / melanoma2026",
                    fontSize = 12.sp,
                    color = Color.Gray,
                    textAlign = TextAlign.Center,
                    fontStyle = androidx.compose.ui.text.font.FontStyle.Italic
                )
            }
        }

        Spacer(modifier = Modifier.height(24.dp))
        Text(
            text = "© 2026 Proyecto Melanoma | Versión 1.1.0",
            fontSize = 12.sp,
            color = Color.Gray
        )
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RegisterScreen(
    viewModel: AuthViewModel,
    onBackToLogin: () -> Unit
) {
    var email by remember { mutableStateOf("") }
    var fullName by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    val authState by viewModel.authState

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
            colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface)
        ) {
            Column(
                modifier = Modifier.padding(24.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Text(
                    text = "Crear Cuenta",
                    fontSize = 24.sp,
                    fontWeight = FontWeight.Bold,
                    color = Color(0xFF002b45),
                    modifier = Modifier.padding(bottom = 24.dp)
                )

                OutlinedTextField(
                    value = fullName,
                    onValueChange = { fullName = it },
                    label = { Text("Nombre Completo") },
                    modifier = Modifier.fillMaxWidth()
                )

                Spacer(modifier = Modifier.height(16.dp))

                OutlinedTextField(
                    value = email,
                    onValueChange = { email = it },
                    label = { Text("Correo Electrónico") },
                    modifier = Modifier.fillMaxWidth()
                )

                Spacer(modifier = Modifier.height(16.dp))

                var passwordVisible by remember { mutableStateOf(false) }

                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Contraseña") },
                    visualTransformation = if (passwordVisible) VisualTransformation.None else PasswordVisualTransformation(),
                    trailingIcon = {
                        val image = if (passwordVisible)
                            Icons.Filled.Visibility
                        else Icons.Filled.VisibilityOff

                        val description = if (passwordVisible) "Ocultar contraseña" else "Mostrar contraseña"

                        IconButton(onClick = { passwordVisible = !passwordVisible }) {
                            Icon(imageVector = image, contentDescription = description, tint = Color(0xFF0077b6))
                        }
                    },
                    modifier = Modifier.fillMaxWidth()
                )

                if (authState is AuthState.Error) {
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = (authState as AuthState.Error).message,
                        color = Color(0xFFD32F2F),
                        fontSize = 13.sp
                    )
                }

                Spacer(modifier = Modifier.height(24.dp))

                Button(
                    onClick = { viewModel.register(email, password, fullName) },
                    modifier = Modifier.fillMaxWidth().height(50.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6)),
                    enabled = authState !is AuthState.Loading
                ) {
                    if (authState is AuthState.Loading) {
                        CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                    } else {
                        Text("Registrarse", fontSize = 16.sp)
                    }
                }

                Spacer(modifier = Modifier.height(16.dp))

                Text(
                    text = "Volver al inicio de sesión",
                    color = Color(0xFF0077b6),
                    fontSize = 14.sp,
                    modifier = Modifier.clickable { onBackToLogin() }
                )
            }
        }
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
                    containerColor = MaterialTheme.colorScheme.primary,
                    titleContentColor = MaterialTheme.colorScheme.onPrimary,
                    navigationIconContentColor = MaterialTheme.colorScheme.onPrimary
                )
            )
        },
        bottomBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        Brush.verticalGradient(
                            listOf(MaterialTheme.colorScheme.primary, MaterialTheme.colorScheme.primary.copy(alpha = 0.8f))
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
fun DashboardScreen(
    onNavigateToDiagnostic: () -> Unit,
    onNavigateToHistory: () -> Unit,
    onNavigateToProfile: () -> Unit,
    onLogout: () -> Unit
) {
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
                style = MaterialTheme.typography.titleLarge,
                fontSize = 28.sp,
                color = MaterialTheme.colorScheme.primary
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
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary)
            ) {
                Text("Diagnóstico del lunar", fontSize = 18.sp)
            }
            
            Spacer(modifier = Modifier.height(16.dp))
            
            OutlinedButton(
                onClick = onNavigateToHistory,
                modifier = Modifier.fillMaxWidth().height(60.dp)
            ) {
                Text("Historial de Diagnósticos", fontSize = 18.sp, color = MaterialTheme.colorScheme.primary)
            }

            Spacer(modifier = Modifier.height(16.dp))

            OutlinedButton(
                onClick = onNavigateToProfile,
                modifier = Modifier.fillMaxWidth().height(60.dp)
            ) {
                Text("Mis datos y contraseña", fontSize = 18.sp, color = Color(0xFF002b45))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosticScreen(
    onBack: () -> Unit,
    onPredictionSuccess: () -> Unit,
    onLogout: () -> Unit,
    viewModel: DiagnosticViewModel = viewModel()
) {
    var imageUri by remember { mutableStateOf<android.net.Uri?>(null) }
    val predictionState by viewModel.predictionState.collectAsState()
    val context = LocalContext.current

    // Observe prediction state to navigate to result screen
    LaunchedEffect(predictionState) {
        if (predictionState is PredictionState.Success) {
            onPredictionSuccess()
        }
    }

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
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Volver", tint = Color(0xFF0077b6))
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
                    .height(250.dp)
                    .border(2.dp, Color.LightGray, RoundedCornerShape(12.dp))
                    .background(Color(0xFFFAFAFA)),
                contentAlignment = Alignment.Center
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    if (imageUri != null) {
                        Text("✅ Imagen seleccionada", color = Color(0xFF388E3C), fontWeight = FontWeight.Bold)
                        Spacer(modifier = Modifier.height(16.dp))
                        Button(
                            onClick = { galleryLauncher.launch("image/*") },
                            colors = ButtonDefaults.buttonColors(containerColor = Color.LightGray),
                            enabled = predictionState !is PredictionState.Loading
                        ) {
                            Text("Cambiar Imagen", color = Color.Black)
                        }
                    } else {
                        Icon(
                            imageVector = Icons.Default.Info,
                            contentDescription = null,
                            tint = Color.LightGray,
                            modifier = Modifier.size(64.dp)
                        )
                        Spacer(modifier = Modifier.height(16.dp))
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
            
            // Age and clinical context could go here in the future
            
            Spacer(modifier = Modifier.height(32.dp))
            
            Button(
                onClick = {
                    imageUri?.let { uri ->
                        val file = UriUtils.uriToFile(context, uri)
                        if (file != null) {
                            viewModel.predict(file)
                        }
                    }
                },
                modifier = Modifier.fillMaxWidth().height(60.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6)),
                enabled = imageUri != null && predictionState !is PredictionState.Loading
            ) {
                if (predictionState is PredictionState.Loading) {
                    CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                } else {
                    Text("Predecir", fontSize = 18.sp)
                }
            }

            Spacer(modifier = Modifier.height(24.dp))

            if (predictionState is PredictionState.Error) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    colors = CardDefaults.cardColors(containerColor = Color(0xFFFFEBEE)),
                    shape = RoundedCornerShape(12.dp)
                ) {
                    Text(
                        text = "Error: ${(predictionState as PredictionState.Error).message}",
                        modifier = Modifier.padding(16.dp),
                        color = Color(0xFFD32F2F),
                        fontSize = 14.sp,
                        textAlign = TextAlign.Center
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HistoryScreen(
    onBack: () -> Unit, 
    onLogout: () -> Unit,
    onItemClick: (DiagnosisHistory) -> Unit,
    viewModel: HistoryViewModel = viewModel()
) {
    var searchQuery by remember { mutableStateOf("") }
    val historyState by viewModel.historyState

    LaunchedEffect(Unit) {
        viewModel.fetchHistory()
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Historial de Diagnósticos") },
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
            // Search Bar
            OutlinedTextField(
                value = searchQuery,
                onValueChange = { 
                    searchQuery = it
                    viewModel.fetchHistory(it)
                },
                label = { Text("Buscar diagnóstico (ej: Melanoma)") },
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                singleLine = true,
                placeholder = { Text("Escribe para buscar...") }
            )

            Spacer(modifier = Modifier.height(16.dp))

            when (historyState) {
                is HistoryState.Loading -> {
                    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(color = Color(0xFF0077b6))
                    }
                }
                is HistoryState.Success -> {
                    val items = (historyState as HistoryState.Success).items
                    if (items.isEmpty()) {
                        EmptyHistoryView()
                    } else {
                        androidx.compose.foundation.lazy.LazyColumn(
                            modifier = Modifier.fillMaxSize(),
                            verticalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            items(items.size) { index ->
                                HistoryCard(items[index], onItemClick)
                            }
                        }
                    }
                }
                is HistoryState.Error -> {
                    Text(
                        text = (historyState as HistoryState.Error).message,
                        color = Color.Red,
                        modifier = Modifier.padding(16.dp)
                    )
                }
                else -> {}
            }
        }
    }
}

@Composable
fun EmptyHistoryView() {
    Column(
        modifier = Modifier.fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.Center
    ) {
        Icon(
            imageVector = Icons.Default.Info,
            contentDescription = null,
            modifier = Modifier.size(64.dp),
            tint = Color.LightGray
        )
        Spacer(modifier = Modifier.height(16.dp))
        Text(
            text = "No se encontraron resultados",
            fontSize = 18.sp,
            color = Color.Gray,
            textAlign = TextAlign.Center
        )
    }
}

@Composable
fun HistoryCard(diagnosis: DiagnosisHistory, onClick: (DiagnosisHistory) -> Unit) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick(diagnosis) },
        shape = RoundedCornerShape(12.dp),
        colors = CardDefaults.cardColors(containerColor = Color.White),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Row(
            modifier = Modifier.padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            // Display actual image using Coil
            val imageUrl = if (diagnosis.imagePath.startsWith("http")) {
                diagnosis.imagePath
            } else {
                BuildConfig.BASE_URL.removeSuffix("/") + diagnosis.imagePath
            }
            
            AsyncImage(
                model = ImageRequest.Builder(LocalContext.current)
                    .data(imageUrl)
                    .crossfade(true)
                    .build(),
                contentDescription = "Imagen analizada",
                contentScale = ContentScale.Crop,
                modifier = Modifier
                    .size(60.dp)
                    .clip(RoundedCornerShape(8.dp))
                    .background(Color(0xFFE3F2FD))
            )

            Spacer(modifier = Modifier.width(16.dp))

            Column(modifier = Modifier.weight(1f)) {
                val isHighRisk = diagnosis.screening?.isHighRisk == true
                val statusColor = if (isHighRisk) Color(0xFFD32F2F) else Color(0xFF388E3C)
                
                Text(
                    text = diagnosis.result,
                    fontWeight = FontWeight.Bold,
                    fontSize = 16.sp,
                    color = Color(0xFF002b45),
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Text(
                    text = "Probabilidad: ${String.format("%.1f", diagnosis.confidence * 100)}%",
                    fontSize = 14.sp,
                    color = if (diagnosis.confidence > 0.5) statusColor else Color.Gray,
                    fontWeight = if (diagnosis.confidence > 0.5) FontWeight.Medium else FontWeight.Normal
                )
                Text(
                    text = diagnosis.date.take(10), // Show only date part
                    fontSize = 12.sp,
                    color = Color.LightGray
                )
            }
            
            // Download button for history item
            val context = LocalContext.current
            IconButton(onClick = { downloadReport(context, diagnosis.id) }) {
                Icon(
                    imageVector = Icons.Default.Download,
                    contentDescription = "Descargar PDF",
                    tint = Color(0xFF0077b6)
                )
            }
        }
    }
}

fun downloadReport(context: Context, caseId: Int?) {
    if (caseId == null) {
        Toast.makeText(context, "ID de caso no disponible", Toast.LENGTH_SHORT).show()
        return
    }
    
    val url = "${BuildConfig.BASE_URL.removeSuffix("/")}/reporte/$caseId/pdf"
    
    try {
        val request = DownloadManager.Request(Uri.parse(url))
            .setTitle("Informe Melanoma #$caseId")
            .setDescription("Descargando informe médico en PDF")
            .setNotificationVisibility(DownloadManager.Request.VISIBILITY_VISIBLE_NOTIFY_COMPLETED)
            .setDestinationInExternalPublicDir(Environment.DIRECTORY_DOWNLOADS, "Informe_Melanoma_$caseId.pdf")
            .setAllowedOverMetered(true)
            .setAllowedOverRoaming(true)

        val downloadManager = context.getSystemService(Context.DOWNLOAD_SERVICE) as DownloadManager
        downloadManager.enqueue(request)
        
        Toast.makeText(context, "Iniciando descarga...", Toast.LENGTH_SHORT).show()
    } catch (e: Exception) {
        Toast.makeText(context, "Error al iniciar descarga: ${e.message}", Toast.LENGTH_LONG).show()
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProfileScreen(
    onBack: () -> Unit,
    onLogout: () -> Unit,
    viewModel: ProfileViewModel = viewModel()
) {
    val profileState by viewModel.profileState
    val updateState by viewModel.updateState
    val scrollState = rememberScrollState()

    // Form states
    var name by remember { mutableStateOf("") }
    var age by remember { mutableStateOf("") }
    var hasHistory by remember { mutableStateOf(false) }
    var profession by remember { mutableStateOf("") }
    var zipCode by remember { mutableStateOf("") }
    var weight by remember { mutableStateOf("") }

    LaunchedEffect(Unit) {
        viewModel.getProfile()
    }

    LaunchedEffect(profileState) {
        if (profileState is ProfileState.Success) {
            val p = (profileState as ProfileState.Success).profile
            name = p.name ?: ""
            age = p.age?.toString() ?: ""
            hasHistory = p.historyMelanoma?.lowercase() == "si"
            profession = p.profession ?: ""
            zipCode = p.zipCode ?: ""
            weight = p.weight?.toString() ?: ""
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Mi Perfil") },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Volver")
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
        if (profileState is ProfileState.Loading) {
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                CircularProgressIndicator()
            }
        } else {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(padding)
                    .verticalScroll(scrollState)
                    .padding(16.dp),
                horizontalAlignment = Alignment.CenterHorizontally
            ) {
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(12.dp),
                    colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                    elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
                ) {
                    Column(Modifier.padding(20.dp)) {
                        Text("Información Personal", fontWeight = FontWeight.Bold, fontSize = 18.sp, color = Color(0xFF002b45))
                        Spacer(Modifier.height(20.dp))

                        OutlinedTextField(
                            value = name,
                            onValueChange = { name = it },
                            label = { Text("Nombre y Apellidos") },
                            modifier = Modifier.fillMaxWidth(),
                            enabled = false 
                        )

                        Spacer(Modifier.height(16.dp))

                        OutlinedTextField(
                            value = age,
                            onValueChange = { age = it },
                            label = { Text("Edad") },
                            modifier = Modifier.fillMaxWidth()
                        )

                        Spacer(Modifier.height(16.dp))

                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Checkbox(checked = hasHistory, onCheckedChange = { hasHistory = it })
                            Text("Antecedentes familiares de melanoma", fontSize = 14.sp)
                        }

                        Spacer(Modifier.height(16.dp))

                        OutlinedTextField(
                            value = profession,
                            onValueChange = { profession = it },
                            label = { Text("Profesión") },
                            modifier = Modifier.fillMaxWidth()
                        )

                        Spacer(Modifier.height(16.dp))

                        OutlinedTextField(
                            value = zipCode,
                            onValueChange = { zipCode = it },
                            label = { Text("Código Postal") },
                            modifier = Modifier.fillMaxWidth()
                        )

                        Spacer(Modifier.height(16.dp))

                        OutlinedTextField(
                            value = weight,
                            onValueChange = { weight = it },
                            label = { Text("Peso (kg)") },
                            modifier = Modifier.fillMaxWidth()
                        )

                        Spacer(Modifier.height(32.dp))

                        Button(
                            onClick = {
                                viewModel.updateProfile(UserProfile(
                                    age = age.toIntOrNull(),
                                    historyMelanoma = if (hasHistory) "si" else "no",
                                    profession = profession,
                                    zipCode = zipCode,
                                    weight = weight.toDoubleOrNull(),
                                    name = name
                                ))
                                weight.toDoubleOrNull()?.let { viewModel.updateWeight(it) }
                            },
                            modifier = Modifier.fillMaxWidth().height(50.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6)),
                            enabled = updateState !is ResultState.Loading
                        ) {
                            if (updateState is ResultState.Loading) {
                                CircularProgressIndicator(color = Color.White, modifier = Modifier.size(24.dp))
                            } else {
                                Text("Guardar Cambios")
                            }
                        }

                        if (updateState is ResultState.Success) {
                            Text(
                                "✅ ${(updateState as ResultState.Success).message}",
                                color = Color(0xFF388E3C),
                                fontSize = 14.sp,
                                modifier = Modifier.padding(top = 16.dp)
                            )
                        } else if (updateState is ResultState.Error) {
                            Text(
                                "❌ ${(updateState as ResultState.Error).message}",
                                color = Color.Red,
                                fontSize = 14.sp,
                                modifier = Modifier.padding(top = 16.dp)
                            )
                        }
                    }
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ResultScreen(
    result: PredictionResult,
    onBack: () -> Unit,
    onNewScan: () -> Unit
) {
    val scrollState = rememberScrollState()
    
    // Web-like alert logic
    val isHighRisk = result.screening.isHighRisk
    val heroColor = if (isHighRisk) Color(0xFFD32F2F) else Color(0xFF00796B)
    val heroTitle = if (isHighRisk) "ALERTA: Riesgo Detectado" else "Resultado: Favorable"

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Informe Detallado", fontWeight = FontWeight.Bold) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Dashboard")
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .verticalScroll(scrollState)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            // Hero Card (Web-inspired Alert)
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = heroColor),
                shape = RoundedCornerShape(16.dp),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = heroTitle,
                        color = Color.White,
                        fontSize = 22.sp,
                        fontWeight = FontWeight.Bold
                    )
                    Spacer(modifier = Modifier.height(12.dp))
                    Text(
                        text = "Predicción: ${result.prediction}",
                        color = Color.White,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Medium
                    )
                    Text(
                        text = "Tipo: ${result.type}",
                        color = Color.White.copy(alpha = 0.8f),
                        fontSize = 14.sp
                    )
                    
                    Spacer(modifier = Modifier.height(16.dp))
                    HorizontalDivider(color = Color.White.copy(alpha = 0.3f))
                    Spacer(modifier = Modifier.height(16.dp))
                    
                    Text(
                        text = result.screening.action,
                        color = Color.White,
                        fontSize = 15.sp,
                        fontWeight = FontWeight.Bold,
                        textAlign = TextAlign.Center
                    )
                }
            }

            Spacer(modifier = Modifier.height(32.dp))

            // Probabilities Table Header
            Text(
                text = "Detalle de Probabilidades",
                fontSize = 20.sp,
                fontWeight = FontWeight.Bold,
                color = Color(0xFF002b45),
                modifier = Modifier.align(Alignment.Start)
            )
            Text(
                text = "Desglose por categoría de lesión cutánea",
                fontSize = 14.sp,
                color = Color.Gray,
                modifier = Modifier.align(Alignment.Start)
            )
            
            Spacer(modifier = Modifier.height(16.dp))

            // Probability Bars
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface),
                shape = RoundedCornerShape(12.dp),
                border = BorderStroke(1.dp, Color.LightGray.copy(alpha = 0.5f))
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    result.probabilities.entries.sortedByDescending { it.value }.forEach { (label, prob) ->
                        Column(modifier = Modifier.padding(vertical = 8.dp)) {
                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween
                            ) {
                                Text(
                                    text = label, 
                                    fontWeight = if (label == result.prediction) FontWeight.Bold else FontWeight.Normal,
                                    fontSize = 15.sp
                                )
                                Text(
                                    text = "${String.format("%.1f", prob * 100)}%",
                                    fontWeight = FontWeight.Bold,
                                    color = if (prob > 0.5) heroColor else Color.Black
                                )
                            }
                            Spacer(modifier = Modifier.height(4.dp))
                            // Simple horizontal bar
                            Box(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .height(8.dp)
                                    .background(Color.LightGray.copy(alpha = 0.2f), RoundedCornerShape(4.dp))
                            ) {
                                Box(
                                    modifier = Modifier
                                        .fillMaxWidth(fraction = prob.toFloat())
                                        .height(8.dp)
                                        .background(
                                            if (label == result.prediction) heroColor else Color(0xFF0077b6).copy(alpha = 0.6f), 
                                            RoundedCornerShape(4.dp)
                                        )
                                )
                            }
                        }
                    }
                }
            }

            Spacer(modifier = Modifier.height(32.dp))

            // Legal disclaimer
            Text(
                text = "⚠️ ADVERTENCIA: Este informe es informativo y orientativo. No constituye un diagnóstico médico. Consulte siempre con un dermatólogo colegiado antes de tomar cualquier decisión médica.",
                fontSize = 12.sp,
                color = Color.DarkGray,
                textAlign = TextAlign.Center,
                fontStyle = androidx.compose.ui.text.font.FontStyle.Italic,
                modifier = Modifier.padding(horizontal = 16.dp)
            )

            Spacer(modifier = Modifier.height(32.dp))

            Button(
                onClick = onNewScan,
                modifier = Modifier.fillMaxWidth().height(56.dp),
                colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.secondary)
            ) {
                Text("Realizar Nuevo Análisis", fontSize = 16.sp)
            }
            
            Spacer(modifier = Modifier.height(12.dp))

            // Export to PDF button
            val context = LocalContext.current
            Button(
                onClick = { downloadReport(context, result.id) },
                modifier = Modifier.fillMaxWidth().height(56.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF455A64)),
                shape = RoundedCornerShape(12.dp)
            ) {
                Icon(Icons.Default.Download, contentDescription = null, modifier = Modifier.size(20.dp))
                Spacer(Modifier.width(8.dp))
                Text("Exportar a PDF", fontSize = 16.sp)
            }
            
            Spacer(modifier = Modifier.height(12.dp))
            
            OutlinedButton(
                onClick = onBack,
                modifier = Modifier.fillMaxWidth().height(56.dp)
            ) {
                Text("Volver al Dashboard", fontSize = 16.sp, color = Color(0xFF0077b6))
            }

            Spacer(modifier = Modifier.height(48.dp))
        }
    }
}