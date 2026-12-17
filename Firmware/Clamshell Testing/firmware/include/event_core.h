/*
 * =============================================================================
 *  event_core.h  —  run Arduino's network-event task on core 0
 * =============================================================================
 *  This header is not #included by any file. platformio.ini passes
 *  "-include event_core.h" to the compiler, which inserts it at the top of
 *  EVERY source file it compiles, including the Arduino WiFi/Network library.
 *
 *  WHY
 *  Arduino creates a task called "arduino_events" (priority 19) on the core
 *  named by ARDUINO_EVENT_RUNNING_CORE (libraries/Network/src/NetworkEvents.cpp).
 *  The framework's build script always passes -DARDUINO_EVENT_RUNNING_CORE=1,
 *  which puts that task on core 1, next to our capture loop. Each WiFi event
 *  (e.g. "scan finished") then paused the capture long enough to miss 1-3
 *  conversions at 4 kSPS (Experiment F, WiFi scanning, every full run).
 *
 *  HOW
 *  The compiler reads "-include" files AFTER all "-D" options, so the #undef
 *  below removes the framework's value and we define our own. Core 0 is where
 *  the WiFi driver already runs, so nothing is lost there.
 * =============================================================================
 */
#pragma once
#undef  ARDUINO_EVENT_RUNNING_CORE      // forget the framework's "1"
#define ARDUINO_EVENT_RUNNING_CORE 0    // network events on core 0; core 1 = capture loop only
