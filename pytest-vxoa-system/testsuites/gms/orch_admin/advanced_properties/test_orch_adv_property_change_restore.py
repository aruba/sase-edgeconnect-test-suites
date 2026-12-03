import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.advanced_properties,
    pytest.mark.test_advPropertiesChangeRestore
]

class TestAdvPropertiesChangeRestore(unittest.TestCase):
    """
    Sel-1351:Verify every property can be changed and applied.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_advPropertiesChangeRestore(self):
        self.aps = aps = AdvProperties()
        menu = Menu()
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        
        self.step.genStep("Change every properties.")
        tb_dt = self.aps.tb.data()
        org_data = copy.deepcopy(tb_dt)
        for td in tb_dt:
            if td[0] in [aps.el['text pro_daod'], aps.el['text pro_et']]:
                td[1] = 'false' if td[1] == 'true' else 'true'
            elif td[0] == aps.el['text pro_etn']:
                td[1] = td[1][9:]
            elif td[0] == aps.el['text pro_mi']:
                td[1] = 'eth0'
            elif td[0] == aps.el['text pro_sec']:
                last_sec = td[1].split(',')[-1]
                td[1] = td[1].replace(last_sec,'')
            elif td[0] == aps.el['text pro_sep']:
                last_sep = td[1].split(',')[-1]
                td[1] = td[1].replace(last_sep,'')
            elif td[0] == aps.el['text pro_sic']:
                td[1] = td[1] + ',' + last_sec
            elif td[0] == aps.el['text pro_sip']:
                td[1] = td[1] + ',' + last_sep
            else:
                td[1] = str(int(td[1])+5)
            self.aps.be.inputbox(comment='Search',section=self.aps.el['text title']).set(td[0])
            self.aps.tb.set(1, [None,td[1]])
        
        self.step.genStep('Verify button "{}" is enabled.'.format(aps.el['button apply']))
        btn_apply = aps.be.button(ui_name=aps.el['button apply'], section=aps.el['text title'])
        assert_true(btn_apply.is_enabled())
        
        self.step.genStep('Click button l"{}" and verify confirm dailog is popped out.'.format(aps.el['button apply']))
        btn_apply.click(1)
        assert_true(aps.be.text(ui_name=aps.el['text restart_title']).is_displayed())
        assert_true(aps.be.text(ui_name=aps.el['text restart_msg']).is_displayed())
        
        self.step.genStep('Click OK and verify message about restart is popped out.')
        t1 = time.time()
        aps.be.button(ui_name=aps.el['button ok']).click(1)
        assert_true(aps.be.text(ui_name=aps.el['text rebooting']).is_displayed())
        assert_true(aps.be.text(ui_name=aps.el['text try_connect']).is_displayed())
        
        self.step.genStep('Waiting reboot ok and relogin gms.')
        aps.waitWaitingDialogInvisiable(120)
        self.reboot_time = time.time() - t1
        assert_true(Login().login())
        
        self.step.genStep('Verify all properties are changed through checking web UI.')
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        assert_equal(tb_dt, self.aps.tb.data())
        
        self.step.genStep('Verify all properties are changed through checking rest url.')
        rt_dt = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        for td in tb_dt:
            if rt_dt[td[0]] == True:
                rt_dt[td[0]] = 'true'
            elif rt_dt[td[0]] == False:
                rt_dt[td[0]] = 'false'
            else:
                rt_dt[td[0]] = str(rt_dt[td[0]])
            assert_equal(rt_dt[td[0]], td[1])
        
        self.step.genStep('Click restore button.')
        aps.be.button(ui_name=aps.el['button restore']).click()
        
        self.step.genStep('Verify button "{}" is enabled.'.format(aps.el['button apply']))
        btn_apply = aps.be.button(ui_name=aps.el['button apply'], section=aps.el['text title'])
        assert_true(btn_apply.is_enabled())
        
        self.step.genStep('Click apply and confirm it to reboot gms.')
        btn_apply.click(3)
        aps.be.button(ui_name=aps.el['button ok']).click(1)
        assert_true(aps.be.text(ui_name=aps.el['text rebooting']).is_displayed())
        aps.waitWaitingDialogInvisiable(120)
        
        self.step.genStep('Relogin gms.')
        assert_true(Login().login())
        
        self.step.genStep('Verify all properties are restored through checking web UI.')
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        assert_equal(org_data, self.aps.tb.data())
        
        self.step.genStep('Verify all properties are changed through checking rest url.')
        rt_dt = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES)
        def_vals = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES_DEFAULT_VALUE)
        assert_equal(rt_dt,def_vals)
        
        self.step.genStep('Close this dialog and logout.')
        self.aps.be.button(ui_name=self.aps.el['button xclose'], section=self.aps.el['text title']).click(1)
        Logout().logout()
        
    def tearDown(self):
        try:
            self.step.genStep('Restore every property through GMS rest.')
            def_vals = getGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES_DEFAULT_VALUE)
            putGmsRestSession(GmsRestURL.ADVANCED_PROPERTIES, def_vals)
            postGmsRestSession(GmsRestURL.GMSSERVER_RESTART, True)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            time.sleep(self.reboot_time)
            Sel().quit()
