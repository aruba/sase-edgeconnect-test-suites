import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.datetimetab,
    pytest.mark.test_datetimetab_edit_cancel
]
class TestDateTimeTabEditCancel(GmsEditCancelTemp,unittest.TestCase):
    """
    Verify button "Cancel" of Edit dialog in DateTime tab works well.
    author: yizhang
    """
    def init(self):
        self.report = DateTimeTab()
        self.report.vel = self.report.be.el['vxoa_admin_datetime']
    
    def extra(self):
        self.time_zone = self.report.be.select(ui_name=self.report.vel['select def_timezone'], section=self.edit_section)
        dtc = self.report.be.icon(attr=self.report.vel['icon dtc']).xpath
        self.manual = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_manual'], section=dtc)
        self.date = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_date'], axes='following-sibling', section=dtc)
        self.time = self.report.be.inputbox(ui_name=self.report.vel['inputbox def_time'], axes='following-sibling', section=dtc)
        nc = self.report.be.icon(attr=self.report.vel['icon nc']).xpath
        self.ntp = self.report.be.radiobutton(ui_name=self.report.vel['radiobutton def_ntp'], section=nc)
        self.add = self.report.be.button(ui_name=self.report.vel['button def_add'], section=nc)
        self.report.vtb = self.report.tb(table=nc)
        
    def config(self):
        self.time_zone.set(random.choice(self.time_zone.options))
        self.ntp.set(True)
        self.add.click()
        self.report.vtb.set(value=[genIpAddr()[0], random.randint(1,3)])
        self.manual.set(True)
        self.date.set("2011/01/01")
        self.time.set("01:01:01")
        
    def getSettings(self):
        settings = []
        settings.append(self.time_zone.value)
        settings.append(self.manual.value)
        settings.append(self.date.value)
        settings.append(self.time.value)
        settings.append(self.ntp.value)
        settings.append(sorted(self.report.vtb.data()))
        return settings
    
    def test_DateTimeTabEditCancel(self):
        self.gmsEditCancelTemp()
