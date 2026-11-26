from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_descuenta_stock_con_pago_aprobado(mocker, capsys):
    db = FakeDb(stock={"TAZA": 9}, prices={"TAZA": 7.50})
    pasarela = mocker.Mock(spec=PaymentGateway)
    pasarela.charge.return_value = {
        "approved": True,
        "transaction_id": "tx_taza_01",
    }
    servicio = OrderService(db, pasarela)

    mocker.patch("app.cli.build_service", return_value=servicio)
    mocker.patch("builtins.input", side_effect=["TAZA", "2", "tok_prueba"])

    codigo_salida = cli.main()

    assert codigo_salida == 0
    assert "OK: pedido ORD-1 confirmado" in capsys.readouterr().out
    assert db.get_stock("TAZA") == 7