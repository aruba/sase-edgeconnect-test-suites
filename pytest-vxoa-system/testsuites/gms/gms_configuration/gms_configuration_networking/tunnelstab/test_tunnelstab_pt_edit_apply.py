import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_pt_edit_apply
]
class TestTunnelsTabPtEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Tunnels PT tab works well.
    author: llei
    """
    def init(self):
        self.report = TunnelsTab('Passthrough')
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']

    def before(self):
        self.step.genStep('Switch to passthrough tunnel table.')
        self.report.be.button(ui_name=self.report.el['button def_passthrough']).click(2)

    def config(self):
        self.columns = [self.report.el['table pt_edit']]

        self.report.vtb = self.report.tb(table=self.report.be.icon(attr=self.report.el['icon edit_dlg'],ignore_hidden=True).xpath)
        self.report.vtb.delete()
        time.sleep(10)
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel']).click()
        pt_pt_tunnel = genRandomChar('alphabet', 8)
        remote_ip = genIpAddr()[0]
        opr_stat = 'up - active'
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        #ip1= '<redacted-ip>'
        local_ip = self.tb_para['SP1_APPIP']
        self.report.vtb.set(value={self.report.vel['table pt_pt_tunnel']:pt_pt_tunnel, self.report.vel['table pt_remote_ip']:remote_ip})

        self.conf_settings = [self.app_name, pt_pt_tunnel, opr_stat, local_ip ,remote_ip,'no_encap','none','','4000']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)

    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_TunnelsTabPtEditApply(self):
        self.gmsEditApplyTemp()
