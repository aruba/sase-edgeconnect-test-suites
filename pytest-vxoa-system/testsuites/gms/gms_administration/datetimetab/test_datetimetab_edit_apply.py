import lab_credentials
import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_edit_apply
]
class TestDateTimeTabEditApply(GmsEditApplyTemp,unittest.TestCase):
    """
    Verify button "Apply" of Edit dialog in DateTime tab works well.
    author: llei
    """
    def init(self):
        self.report = DateTimeTab()
        self.report.vel = self.report.be.el['vxoa_admin_datetime']
        
    def config(self):
        self.columns = [self.report.el['table edit'],self.report.el['table app_datetime'],self.report.el['table gms_delta'],self.report.el['table brs_delta']]

        self.time_zone = self.report.be.select(ui_name=self.report.vel['select def_timezone'], section=self.edit_section)
        self.nc = self.report.be.icon(attr=self.report.vel['icon nc']).xpath
        self.ntp = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_ntp'], section=self.nc)
        self.add = self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.nc)
        self.report.vtb = self.report.tb(table=self.nc)
        time_zone = random.choice(self.time_zone.options)
        ntp_server = genIpAddr()[0]
        #ran_version = random.randint(3,4)
        ran_version = '3'
        self.time_zone.set(time_zone)
        self.ntp.set(True)
        self.conf_settings = [self.app_name, time_zone, "Yes", ntp_server+"(Version "+str(ran_version)+")"]
        self.step.genInfo("self.conf_settings===%s."%self.conf_settings)
        self.report.vtb.delete()
        self.add.click()
        self.report.vtb.set(value=[ntp_server,ran_version])

    def rebootAppliance(self):
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

    def restore(self):
        self.report.tb.select(row=1, column=self.report.el['table edit'], click=10)
        time.sleep(30)
        self.report.vtb.delete()
        ran_version = '4'
        ntp_server = (lab_credentials.get('ip_2920'))
        self.report.be.select(ui_name=self.report.vel['select def_timezone'], section=self.edit_section).set('UTC')
        self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_ntp'], section=self.nc).set(True)
        self.report.be.button(ui_name=self.report.vel['button def_add'], section=self.nc).click()
        self.report.vtb.set(value=[ntp_server,ran_version])
        self.report.be.button(ui_name=self.report.vel['button apply']).click(1)
        self.report.waitWaitingDialogInvisiable()
    
    def test_DateTimeTabEditApply(self):
        self.gmsEditApplyTemp()
