import pytest

from app.order_service import OrderService, PaymentRejectedError
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_rechazo_de_pago_no_registra_pedido(requests_mock):
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.50})
    pasarela = PaymentGateway()
    servicio = OrderService(db, pasarela)

    requests_mock.post(
        f"{pasarela.base_url}/charges",
        status_code=402,
        json={"reason": "insufficient_funds"},
    )

    with pytest.raises(PaymentRejectedError):
        servicio.place_order("TAZA", 2, "tok_rechazado")

    assert db.orders == {}
    assert db.get_stock("TAZA") == 9