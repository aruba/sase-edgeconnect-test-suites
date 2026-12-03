import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_edit_cancel
]
class TestNetFlowTabEditCancel(GmsEditCancelTemp, unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in NetFlow tab works well.
    author: yizhang
    """

    def init(self):
        self.report = NetFlowTab()
        self.report.vel = self.report.be.el['vxoa_admin_netflow']

    def extra(self):
        self.flow_exp_en = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_flow_exp_en'], section=self.edit_section)
        self.active_flow_timeout = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_active_flow_timeout'], section=self.edit_section)
        self.wan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_tx'], section=self.edit_section, ignore_hidden=True, num=1)
        self.wan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_rx'], section=self.edit_section, ignore_hidden=True, num=2)
        self.lan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_tx'], section=self.edit_section, ignore_hidden=True, num=3)
        self.lan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_rx'], section=self.edit_section, ignore_hidden=True, num=4)

        self.report.vtb = self.report.tb(table=self.edit_section)

    def config(self):
        self.flow_exp_en.set(True)
        self.active_flow_timeout.set(2)
        self.wan_tx.set(False)
        self.wan_rx.set(True)
        self.lan_tx.set(True)
        self.lan_rx.set(True)

        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        self.report.vtb.set(value={self.report.vel['table hdr_ip']:(lab_credentials.get('ip_3022')), self.report.vel['table hdr_port']:'8888'})

    def getSettings(self):
        settings = []

        settings.append(self.flow_exp_en.value)
        settings.append(self.active_flow_timeout.value)
        settings.append(self.wan_tx.value)
        settings.append(self.wan_rx.value)
        settings.append(self.lan_tx.value)
        settings.append(self.lan_rx.value)

        settings.append(self.report.vtb.data())

        return settings

    def test_NetFlowTabEditCancel(self):
        self.gmsEditCancelTemp()
