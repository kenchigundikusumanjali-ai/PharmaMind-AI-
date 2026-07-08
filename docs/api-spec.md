# API Specification

## 1. Overview
This document outlines the planned backend endpoints for the medical store system.

## 2. Inventory Endpoints
### GET /api/medicines
Returns the list of medicines.

### POST /api/medicines
Adds a new medicine item.

### PUT /api/medicines/{id}
Updates medicine details.

### DELETE /api/medicines/{id}
Deletes a medicine record.

## 3. Billing Endpoints
### POST /api/billing/checkout
Creates an invoice from the cart.

### GET /api/billing/history
Returns previous billing records.

## 4. Analytics Endpoints
### GET /api/analytics/summary
Returns dashboard summary statistics.

### GET /api/analytics/forecast
Returns stock forecast and recommendations.

## 5. Document AI Endpoints
### POST /api/documents/prescription
Uploads a prescription image and returns extracted information.
