"""Prueba de integración 1 - Estrategia TOP-DOWN.

Capa de partida: CLI (capa 1, la más alta).
Componentes reales: CLI (main / run_order) + OrderService.
Dependencias sustituidas:
    - Base de datos           -> FakeDb (3 unidades de TAZA en memoria).
    - Pasarela de pagos       -> mock (mocker.Mock con spec=PaymentGateway).
    - Entrada del usuario     -> builtins.input parcheado.

Escenario: el usuario pide 4 unidades y solo hay 3. La CLI debe mostrar el
error de stock y el servicio no debe llamar a la pasarela, guardar el pedido
ni tocar el inventario.

Justificación: es Top-Down porque la prueba arranca en la capa superior (la
CLI real) y baja hacia el OrderService real; las capas inferiores que aún no
existen (BD y pasarela) se reemplazan con dobles de prueba.
"""

from app import cli
from app.order_service import OrderService
from app.payment_gateway import PaymentGateway
from tests.support.fake_db import FakeDb


def test_cli_muestra_error_sin_stock_y_no_llama_a_la_pasarela(mocker, capsys):
    # Arrange: BD falsa con 3 unidades y pasarela simulada
    db = FakeDb(stock={"TAZA": 3}, prices={"TAZA": 7.5})
    pasarela = mocker.Mock(spec=PaymentGateway)
    servicio = OrderService(db, pasarela)  # servicio REAL

    # La CLI construirá nuestro servicio en lugar del que usa la BD real
    mocker.patch("app.cli.build_service", return_value=servicio)
    # El usuario escribe: producto, cantidad (4) y token
    mocker.patch("builtins.input", side_effect=["TAZA", "4", "tok_prueba"])

    # Act: se ejecuta la CLI real
    codigo_salida = cli.main()
    salida = capsys.readouterr().out

    # Assert: la CLI informa el error de stock y termina con código 1
    assert codigo_salida == 1
    assert salida.startswith("ERROR: sin stock")
    assert "solicitado=4, disponible=3" in salida

    # Assert: el servicio no llegó a cobrar
    pasarela.charge.assert_not_called()

    # Assert: no se registró ningún pedido y el inventario sigue igual
    assert db.orders == {}
    assert db.get_stock("TAZA") == 3
