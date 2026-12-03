import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelstab,
    pytest.mark.test_tunnelstab_edit_apply
]
class TestTunnelsTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in Tunnels tab works well.
    author: llei
    """
    def init(self):
        self.report = TunnelsTab()
        self.report.vel = self.report.be.el['vxoa_conf_app_tunnel']
    
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table hdr_adv_opt'],self.report.el['table traceroute'],self.report.el['table hdr_uptime']]

        self.report.vtb = self.report.tb(table=self.report.be.icon(attr=self.report.vel['icon grid_ctn'],ignore_hidden=True).xpath)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_add_tunnel']).click()
        name = genRandomChar('alphabet', 8)
        remote_ip = genIpAddr()[0]
        opr_stat = "down"
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        #ip1= '<redacted-ip>'
        local_ip = self.tb_para['SP1_APPIP']
        pt_mode = 'udp'
        self.report.vtb.set(value={self.report.vel['table name']:name, self.report.vel['table admin_state']:opr_stat,self.report.vel['table remote_ip']:remote_ip,self.report.vel['table pt_mode']:pt_mode})

        self.conf_settings = [self.app_name, name, opr_stat, '1500(Auto)', local_ip ,remote_ip,'4000(Auto)',pt_mode,'']
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)
        
    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(10)
        self.report.vtb = self.report.tb(table=self.edit_section)
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_apply']).click(1)
        self.report.waitWaitingDialogInvisiable()

    def test_TunnelsTabEditApply(self):
        self.gmsEditApplyTemp()
