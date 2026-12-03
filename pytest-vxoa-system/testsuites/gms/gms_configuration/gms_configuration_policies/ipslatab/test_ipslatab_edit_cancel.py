import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.ipslatab,
    pytest.mark.test_ipslatab_edit_cancel
]
class TestIpslatabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in IP SLA tab works well.
    author: yizhang
    """
    def init(self):
        self.report = IpslaTab()
        self.report.vel = self.report.be.el['vxoa_conf_ipsla']
        self.values = self.drive_data['values']
    
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.edit_section).click(3)
        self.report.be.select(ui_name=self.report.vel['select monitor'], section=self.report.vel['section add_ipsla']).set(self.values[0])
        time.sleep(2)
        self.report.waitWaitingDialogInvisiable()
        self.report.be.select(ui_name=self.report.vel['select interface'], section=self.report.be.icon(attr=self.report.vel['icon monitor']).xpath).set(self.values[1])
        self.report.be.inputbox(ui_name=self.report.vel['inputbox interval'], section=self.report.vel['section add_ipsla']).set(self.values[2])
        self.report.be.select(ui_name=self.report.vel['select down_act'], section=self.report.vel['section add_ipsla']).set(self.values[3])
        self.report.be.select(ui_name=self.report.vel['select up_act'], section=self.report.vel['section add_ipsla']).set(self.values[4])
        self.report.be.textarea(ui_name=self.report.vel['textarea comment'], section=self.report.vel['section add_ipsla']).set(self.values[5])
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.report.vel['section add_ipsla']).click(2)
        
    def getSettings(self):
        settings = []
        self.report.vtb = self.report.tb(table=self.edit_section)
        settings.append(sorted(self.report.vtb.data()))
        return settings
        
    def test_IpslatabEditCancel(self):
        self.gmsEditCancelTemp()
