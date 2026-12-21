package com.apodix.scanner.ui.navigation

import androidx.compose.animation.AnimatedContentTransitionScope
import androidx.compose.animation.EnterTransition
import androidx.compose.animation.ExitTransition
import androidx.compose.animation.core.EaseInOutCubic
import androidx.compose.animation.core.EaseOutCubic
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.BarChart
import androidx.compose.material.icons.rounded.Home
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.apodix.scanner.R
import com.apodix.scanner.theme.NavyPrimary
import com.apodix.scanner.ui.camera.CameraScreen
import com.apodix.scanner.ui.crop.CropScreen
import com.apodix.scanner.ui.detail.DetailScreen
import com.apodix.scanner.ui.expenses.ExpensesScreen
import com.apodix.scanner.ui.library.LibraryScreen
import com.apodix.scanner.ui.preview.PreviewScreen
import com.apodix.scanner.ui.splash.SplashScreen

sealed class Screen(val route: String) {
    object Splash   : Screen("splash")
    object Library  : Screen("library")
    object Camera   : Screen("camera")
    object Crop     : Screen("crop")
    object Preview  : Screen("preview")
    object Expenses : Screen("expenses")
    object Detail   : Screen("detail/{receiptId}") {
        fun createRoute(receiptId: Long) = "detail/$receiptId"
    }
}

private const val TRANSITION_MS = 380

private val enterFromRight: AnimatedContentTransitionScope<*>.() -> EnterTransition = {
    slideInHorizontally(
        initialOffsetX = { it },
        animationSpec = tween(TRANSITION_MS, easing = EaseOutCubic)
    ) + fadeIn(tween(TRANSITION_MS))
}

private val exitToLeft: AnimatedContentTransitionScope<*>.() -> ExitTransition = {
    slideOutHorizontally(
        targetOffsetX = { -it / 3 },
        animationSpec = tween(TRANSITION_MS, easing = EaseInOutCubic)
    ) + fadeOut(tween(TRANSITION_MS))
}

private val enterFromLeft: AnimatedContentTransitionScope<*>.() -> EnterTransition = {
    slideInHorizontally(
        initialOffsetX = { -it / 3 },
        animationSpec = tween(TRANSITION_MS, easing = EaseOutCubic)
    ) + fadeIn(tween(TRANSITION_MS))
}

private val exitToRight: AnimatedContentTransitionScope<*>.() -> ExitTransition = {
    slideOutHorizontally(
        targetOffsetX = { it },
        animationSpec = tween(TRANSITION_MS, easing = EaseInOutCubic)
    ) + fadeOut(tween(TRANSITION_MS))
}

private val fadeEnter: AnimatedContentTransitionScope<*>.() -> EnterTransition = {
    fadeIn(tween(300))
}

private val fadeExit: AnimatedContentTransitionScope<*>.() -> ExitTransition = {
    fadeOut(tween(200))
}

@Composable
fun AppNavigation() {
    val navController = rememberNavController()
    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route

    val showBottomBar = currentRoute == Screen.Library.route || currentRoute == Screen.Expenses.route

    Scaffold(
        bottomBar = {
            if (showBottomBar) {
                NavigationBar(
                    containerColor = MaterialTheme.colorScheme.surface,
                    tonalElevation = 0.dp
                ) {
                    NavigationBarItem(
                        selected = currentRoute == Screen.Library.route,
                        onClick = {
                            navController.navigate(Screen.Library.route) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = {
                            Icon(
                                imageVector = Icons.Rounded.Home,
                                contentDescription = stringResource(id = R.string.title_library),
                                modifier = Modifier.size(26.dp)
                            )
                        },
                        label = {
                            Text(text = "Αρχική", fontSize = 13.sp)
                        },
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = NavyPrimary,
                            unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                            selectedTextColor = NavyPrimary,
                            unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant,
                            indicatorColor = NavyPrimary.copy(alpha = 0.12f)
                        )
                    )

                    NavigationBarItem(
                        selected = currentRoute == Screen.Expenses.route,
                        onClick = {
                            navController.navigate(Screen.Expenses.route) {
                                popUpTo(navController.graph.findStartDestination().id) {
                                    saveState = true
                                }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        icon = {
                            Icon(
                                imageVector = Icons.Rounded.BarChart,
                                contentDescription = stringResource(id = R.string.title_expenses),
                                modifier = Modifier.size(26.dp)
                            )
                        },
                        label = {
                            Text(text = "Έξοδα", fontSize = 13.sp)
                        },
                        colors = NavigationBarItemDefaults.colors(
                            selectedIconColor = NavyPrimary,
                            unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                            selectedTextColor = NavyPrimary,
                            unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant,
                            indicatorColor = NavyPrimary.copy(alpha = 0.12f)
                        )
                    )
                }
            }
        }
    ) { paddingValues ->
        NavHost(
            navController = navController,
            startDestination = Screen.Splash.route,
            modifier = Modifier
                .fillMaxSize()
                .padding(paddingValues),
            enterTransition = { fadeIn(tween(300)) },
            exitTransition  = { fadeOut(tween(200)) }
        ) {
            composable(
                Screen.Splash.route,
                enterTransition = { fadeEnter() },
                exitTransition  = { fadeExit() }
            ) {
                SplashScreen(
                    onNavigateToMain = {
                        navController.navigate(Screen.Library.route) {
                            popUpTo(Screen.Splash.route) { inclusive = true }
                        }
                    }
                )
            }

            composable(
                Screen.Library.route,
                enterTransition  = { fadeEnter() },
                exitTransition   = { fadeExit() },
                popEnterTransition = { fadeEnter() },
                popExitTransition  = { fadeExit() }
            ) {
                LibraryScreen(
                    onNavigateToCamera = { navController.navigate(Screen.Camera.route) },
                    onNavigateToDetail = { id -> navController.navigate(Screen.Detail.createRoute(id)) }
                )
            }

            composable(
                Screen.Camera.route,
                enterTransition  = { enterFromRight() },
                exitTransition   = { exitToLeft() },
                popEnterTransition = { enterFromLeft() },
                popExitTransition  = { exitToRight() }
            ) {
                CameraScreen(
                    onNavigateToPreview = {
                        navController.navigate(Screen.Preview.route) {
                            // Skip the camera in the back stack so "back" from Preview returns to Library
                            popUpTo(Screen.Camera.route) { inclusive = true }
                        }
                    },
                    onNavigateToManualCrop = {
                        navController.navigate(Screen.Crop.route) {
                            popUpTo(Screen.Camera.route) { inclusive = true }
                        }
                    },
                    onNavigateBack   = { navController.popBackStack() }
                )
            }

            composable(
                Screen.Crop.route,
                enterTransition  = { enterFromRight() },
                exitTransition   = { exitToLeft() },
                popEnterTransition = { enterFromLeft() },
                popExitTransition  = { exitToRight() }
            ) {
                CropScreen(
                    onNavigateToPreview = {
                        navController.navigate(Screen.Preview.route) {
                            popUpTo(Screen.Crop.route) { inclusive = true }
                            launchSingleTop = true
                        }
                    },
                    onNavigateBack      = { navController.popBackStack() }
                )
            }

            composable(
                Screen.Preview.route,
                enterTransition  = { enterFromRight() },
                exitTransition   = { exitToLeft() },
                popEnterTransition = { enterFromLeft() },
                popExitTransition  = { exitToRight() }
            ) {
                PreviewScreen(
                    onNavigateToLibrary = {
                        navController.navigate(Screen.Library.route) {
                            popUpTo(Screen.Library.route) { inclusive = true }
                        }
                    },
                    onNavigateToManualCrop = { navController.navigate(Screen.Crop.route) },
                    onNavigateBack = { navController.popBackStack() }
                )
            }

            composable(
                Screen.Expenses.route,
                enterTransition  = { fadeEnter() },
                exitTransition   = { fadeExit() },
                popEnterTransition = { fadeEnter() },
                popExitTransition  = { fadeExit() }
            ) {
                ExpensesScreen()
            }

            composable(
                route = Screen.Detail.route,
                arguments = listOf(navArgument("receiptId") { type = NavType.LongType }),
                enterTransition  = { enterFromRight() },
                exitTransition   = { exitToLeft() },
                popEnterTransition = { enterFromLeft() },
                popExitTransition  = { exitToRight() }
            ) { backStackEntry ->
                val receiptId = backStackEntry.arguments?.getLong("receiptId") ?: 0L
                DetailScreen(
                    receiptId = receiptId,
                    onNavigateBack = { navController.popBackStack() }
                )
            }
        }
    }
}
