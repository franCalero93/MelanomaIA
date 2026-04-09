package com.melanoma.app.presentation.view

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.style.TextAlign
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
    LOGIN, DASHBOARD, DIAGNOSTIC
}

@Composable
fun MainApp() {
    var currentScreen by remember { mutableStateOf(AppScreen.LOGIN) }

    Surface(
        modifier = Modifier.fillMaxSize(),
        color = Color(0xFFF0F4F8)
    ) {
        when (currentScreen) {
            AppScreen.LOGIN -> LoginScreen(onLoginSuccess = { currentScreen = AppScreen.DASHBOARD })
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

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(onLoginSuccess: () -> Unit) {
    var username by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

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
                    onValueChange = { username = it },
                    label = { Text("Usuario") },
                    placeholder = { Text("TECNICO") },
                    modifier = Modifier.fillMaxWidth()
                )
                
                Spacer(modifier = Modifier.height(16.dp))

                OutlinedTextField(
                    value = password,
                    onValueChange = { password = it },
                    label = { Text("Contraseña") },
                    visualTransformation = PasswordVisualTransformation(),
                    modifier = Modifier.fillMaxWidth()
                )

                Spacer(modifier = Modifier.height(32.dp))

                Button(
                    onClick = onLoginSuccess,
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
        
        Spacer(modifier = Modifier.height(48.dp))
        Text(
            text = "© 2026 Proyecto Melanoma | Versión 1.0.2",
            fontSize = 12.sp,
            color = Color.Gray
        )
    }
}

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
                Text("Diagnóstico del Lunar", fontSize = 18.sp)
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
                Text("Mis Datos y Contraseña", fontSize = 18.sp, color = Color(0xFF002b45))
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnosticScreen(onBack: () -> Unit, onLogout: () -> Unit) {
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
                    Text("Selecciona una foto de tu galería", color = Color.Gray)
                    Spacer(modifier = Modifier.height(16.dp))
                    Button(
                        onClick = { /* Abrir galería */ },
                        colors = ButtonDefaults.buttonColors(containerColor = Color.LightGray)
                    ) {
                        Text("Buscar Imagen", color = Color.Black)
                    }
                }
            }
            
            Spacer(modifier = Modifier.height(32.dp))
            
            Button(
                onClick = { /* Llamada a la API de predicción */ },
                modifier = Modifier.fillMaxWidth().height(50.dp),
                colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF0077b6))
            ) {
                Text("Predecir", fontSize = 18.sp)
            }
        }
    }
}