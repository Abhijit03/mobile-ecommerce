# Flutter mobile app 
# Mobile E-Commerce Flutter App

A Flutter application for mobile e-commerce.

## Features

- User authentication (login/register)
- Product browsing and search
- Shopping cart
- Order placement

## Setup

1. Ensure you have Flutter installed on your machine.
2. Clone the repository.
3. Run `flutter pub get` to install dependencies.
4. Update the `baseUrl` in `lib/services/api_service.dart` to match your backend URL.
5. Run `flutter run` to start the app.

## Dependencies

- http: For API calls
- provider: For state management
- shared_preferences: For local storage
- cached_network_image: For image caching

## Backend

This app requires the Flask backend to be running. Make sure the backend is configured and running on the specified URL.