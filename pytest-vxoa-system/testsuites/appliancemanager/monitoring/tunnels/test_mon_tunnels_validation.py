import pytest
from api.common.apmgm_dependency import *
from datetime import datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.mon_tunnels,
    pytest.mark.test_mon_tunnels_validation
]
class TestMonTunnelsValidation(unittest.TestCase):
    """
    sel-649:Data validation in the table
    author: zzhou
    """     
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonTunnels()
    
    def weight(self, val):
        unit = val[-1]
        if unit == 'K':
            return float(val[0:-1])*1000.0
        elif unit == 'M':
            return float(val[0:-1])*1000.0*1000.0
        elif unit == 'G':
            return float(val[0:-1])*1000.0*1000.0*1000.0
        elif unit == 'T':
            return float(val[0:-1])*1000.0*1000.0*1000.0*1000.0
        else:
            return float(val)
        
    def calc(self,val):
        p = val.find('\n')
        return self.weight(val[p+1:])
        
    def verify_data(self, set_a, set_b):
        for i,j in zip(set_a,set_b):
            col = 1
            for m,n in zip(i,j):
                if col > 5:
                    break
                if col == 1 or col == 2:
                    pass
                else:
                    assert_true(self.calc(n) >= self.calc(m))
                col = col + 1
    
    def test_mon_tunnels_validation(self):
        self.tgnfos = createAllTgInfos()
        min = datetime.now().minute
        if (60 - min) <= 4:
            time.sleep(240)
        self.step.genStep("Send flows for 1 minute")
        tb_old = self.page.tb.data()
        sshLogin(self.tgnfos[0], self.tgnfos[1])
        for i in range(1, 6):
            pinging(self.tgnfos[0], self.tgnfos[1])
            time.sleep(10)
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(3)
        self.step.genStep("Wait 2 minutes")
        time.sleep(120)
        assert_true(self.page.be.text(ui_name=self.page.el['text refresh_min_msg'] % 2).is_displayed())
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(3)
        self.step.genStep("Verify the table data is update")
        self.verify_data(tb_old, self.page.tb.data())
        tb_old = self.page.tb.data()
        #verify the data in 12hr view
        self.page.be.button(ui_name=self.page.el['button def_12hr']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(2)
        self.step.genInfo("Verify '%s' is selected." % self.page.el['button def_12hr'])
        assert_false(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_1hr']).loc.get_attribute('class'))
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_12hr']).loc.get_attribute('class'))
        self.verify_data(tb_old, self.page.tb.data())
        tb_old = self.page.tb.data()
        #verify the data in 24hr view
        self.page.be.button(ui_name=self.page.el['button def_24hr']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(2)
        self.step.genInfo("Verify '%s' is selected." % self.page.el['button def_24hr'])
        assert_false(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_12hr']).loc.get_attribute('class'))
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_24hr']).loc.get_attribute('class'))
        self.verify_data(tb_old, self.page.tb.data())
        tb_old = self.page.tb.data()
        #verify the data in 7d view
        self.page.be.button(ui_name=self.page.el['button def_7d']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(2)
        self.step.genInfo("Verify '%s' is selected." % self.page.el['button def_7d'])
        assert_false(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_24hr']).loc.get_attribute('class'))
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_7d']).loc.get_attribute('class'))
        self.verify_data(tb_old, self.page.tb.data())
        tb_old = self.page.tb.data()
        #verify the data in 30d view
        self.page.be.button(ui_name=self.page.el['button def_30d']).click()
        self.page.waitWaitingDialogInvisiable()
        time.sleep(2)
        self.step.genInfo("Verify '%s' is selected." % self.page.el['button def_30d'])
        assert_false(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_7d']).loc.get_attribute('class'))
        assert_true(self.page.be.el['common_element']['icon active_status'] in self.page.be.button(ui_name=self.page.el['button def_30d']).loc.get_attribute('class'))
        self.verify_data(tb_old, self.page.tb.data())

    def tearDown(self):
        try:
            pingAbort(self.tgnfos[0])
            abortSshLogin(self.tgnfos[0])
            clearAllTgInfos(self.tgnfos)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
