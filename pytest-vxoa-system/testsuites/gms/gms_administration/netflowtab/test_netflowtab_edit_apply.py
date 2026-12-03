import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.netflowtab,
    pytest.mark.test_netflowtab_edit_apply
]
class TestNetFlowTabEditApply(GmsEditApplyTemp, unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in NetFlow tab works well.
    author: llei
    """

    def init(self):
        self.report = NetFlowTab()
        self.report.vel = self.report.be.el['vxoa_admin_netflow']

    def config(self):
        self.flow_exp_en = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_flow_exp_en'], section=self.edit_section)
        self.active_flow_timeout = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_active_flow_timeout'], section=self.edit_section)
        self.wan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_tx'], section=self.edit_section, ignore_hidden=True, num=1)
        self.wan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_rx'], section=self.edit_section, ignore_hidden=True, num=2)
        self.lan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_tx'], section=self.edit_section, ignore_hidden=True, num=3)
        self.lan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_rx'], section=self.edit_section, ignore_hidden=True, num=4)

        self.report.vtb = self.report.tb(table=self.edit_section)
        flow_exp_en = True
        active_flow_timeout = 2
        traffic_type= 'Outbound LAN'
        ip_address1 = (lab_credentials.get('ip_3022'))
        port1 = '8888'
        self.flow_exp_en.set(flow_exp_en)
        self.active_flow_timeout.set(active_flow_timeout)
        self.wan_tx.set(False)
        self.wan_rx.set(False)
        self.lan_tx.set(False)
        self.lan_rx.set(True)

        self.report.be.button(ui_name=self.report.vel['button def_add']).click()
        self.report.vtb.set(value={self.report.vel['table hdr_ip']:ip_address1, self.report.vel['table hdr_port']:port1})

        self.conf_settings = [self.app_name, 'Yes' if flow_exp_en else 'No', str(active_flow_timeout), traffic_type,ip_address1,port1,'','']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.flow_exp_en = self.report.be.checkbox(ui_name=self.report.vel['checkbox def_flow_exp_en'], section=self.edit_section)
        self.active_flow_timeout = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_active_flow_timeout'], section=self.edit_section)
        self.wan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_tx'], section=self.edit_section, ignore_hidden=True, num=1)
        self.wan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox wan_rx'], section=self.edit_section, ignore_hidden=True, num=2)
        self.lan_tx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_tx'], section=self.edit_section, ignore_hidden=True, num=3)
        self.lan_rx = self.report.be.checkbox(ui_name=self.report.vel['checkbox lan_rx'], section=self.edit_section, ignore_hidden=True, num=4)

        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()

        flow_exp_en = False
        active_flow_timeout = 1
        self.active_flow_timeout.set(active_flow_timeout)
        self.wan_tx.set(True)
        self.wan_rx.set(False)
        self.lan_tx.set(False)
        self.lan_rx.set(False)
        self.flow_exp_en.set(flow_exp_en)

        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_NetFlowTabEditApply(self):
        self.gmsEditApplyTemp()
