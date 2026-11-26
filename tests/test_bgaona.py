"""Prueba de integración 2 - Estrategia BOTTOM-UP.

Capa de partida: Pasarela de pagos (capa 3).
Componentes reales: PaymentGateway + OrderService.
Dependencias sustituidas:
    - Proveedor HTTP de pagos -> requests_mock (HTTP 200 simulado).
    - Base de datos           -> FakeDb (inventario y pedidos en memoria).
"""

from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb

URL_COBRO = "https://payments.example.com/api/v1/charges"


def test_pago_aprobado_cobra_total_con_iva_y_registra_transaccion(requests_mock):
    # Arrange
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    requests_mock.post(URL_COBRO, status_code=200, json={"transaction_id": "tx_123"})
    servicio = OrderService(db, PaymentGateway())  # pasarela REAL

    # Act
    resultado = servicio.place_order("TAZA", 2, "tok_valido")

    # Assert: se envió un solo cobro de 17.40 (2 x 7.50 = 15.00 + 16 % IVA)
    assert requests_mock.call_count == 1
    assert requests_mock.last_request.json() == {"card_token": "tok_valido", "amount": 17.4}

    # Assert: el servicio confirma el pedido con ese total
    assert resultado == {"order_id": "ORD-1", "total": 17.4, "status": "CONFIRMED"}

    # Assert: el pedido quedó registrado con el ID de la transacción
    assert db.orders["ORD-1"]["transaction_id"] == "tx_123"
    assert db.orders["ORD-1"]["total"] == 17.4