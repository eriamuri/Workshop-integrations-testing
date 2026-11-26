"""Prueba de integración 1 - Estrategia BOTTOM-UP.

Capa de partida: Pasarela de pagos (capa 3, la más baja con código real).
Componentes reales: PaymentGateway + OrderService.
Dependencias sustituidas:
    - Base de datos  -> FakeDb (inventario y pedidos en memoria).
    - Proveedor HTTP de pagos -> requests_mock (respuesta 200 simulada).

Escenario: pago aprobado. Se espera que el pedido se registre con el
transaction_id devuelto por la pasarela y que el stock baje de 9 a 7.
"""

from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb

URL_COBRO = "https://payments.example.com/api/v1/charges"


def test_pedido_aprobado_registra_pedido_y_descuenta_stock(requests_mock):
    # Arrange
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.5})
    pasarela = PaymentGateway()  # código REAL de la pasarela
    requests_mock.post(URL_COBRO, status_code=200, json={"transaction_id": "tx_123"})
    servicio = OrderService(db, pasarela)

    # Act
    resultado = servicio.place_order("TAZA", 2, "tok_valido")

    # Assert: respuesta del servicio (2 x 7.5 = 15.0 + 16 % IVA = 17.4)
    assert resultado == {"order_id": "ORD-1", "total": 17.4, "status": "CONFIRMED"}

    # Assert: la pasarela envió al proveedor el token y el total con IVA
    assert requests_mock.call_count == 1
    assert requests_mock.last_request.json() == {"card_token": "tok_valido", "amount": 17.4}

    # Assert: el pedido quedó guardado con el transaction_id de la pasarela
    assert db.orders["ORD-1"] == {
        "product_id": "TAZA",
        "quantity": 2,
        "total": 17.4,
        "transaction_id": "tx_123",
    }

    # Assert: el inventario se descontó (9 - 2 = 7)
    assert db.get_stock("TAZA") == 7
