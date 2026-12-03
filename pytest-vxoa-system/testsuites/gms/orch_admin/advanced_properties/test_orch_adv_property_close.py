import pytest
from api.common.gms_dependency import *
import copy

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.advanced_properties,
    pytest.mark.test_advPropertiesClose
]

class TestAdvPropertiesClose(unittest.TestCase):
    """
    Sel-1350:Verify button close and icon "X" are works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_advPropertiesClose(self):
        self.aps = aps = AdvProperties()
        menu = Menu()
        time.sleep(30)
        menu.open(aps.menu_nav[0],aps.menu_nav[1])

        self.step.genStep("Verify window for advanced properties is popped out.")
        whl_dlg = aps.be.icon(attr=aps.el['icon whole_dlg'])
        assert_true(whl_dlg.is_displayed())
        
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
                td[1] = int(td[1])+1
            self.aps.be.inputbox(comment='Search',section=self.aps.el['text title']).set(td[0])
            self.aps.tb.set(1, [None,td[1]])
        
        self.step.genStep('Click close icon X and verify the window is closed.')
        aps.be.button(ui_name=aps.el['button xclose'], section=aps.el['text title']).click(1)
        assert_false(whl_dlg.is_existed())
        
        self.step.genStep('Reopen the window, verify every property is not changed.')
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        assert_equal(org_data, self.aps.tb.data())
        
        self.step.genStep('Change every properties.')
        for td in tb_dt:
            self.aps.be.inputbox(comment='Search',section=self.aps.el['text title']).set(td[0])
            self.aps.tb.set(1, [None,td[1]])
        
        self.step.genStep('Click button close and verify the window is closed.')
        aps.be.button(ui_name=aps.el['button close'], section=aps.el['text title']).click(1)
        assert_false(whl_dlg.is_existed())
        
        self.step.genStep('Reopen the window, verify every property is not changed.')
        menu.open(aps.menu_nav[0],aps.menu_nav[1])
        assert_equal(org_data, self.aps.tb.data())
        
    def tearDown(self):
        try:
            self.step.genStep('Close this dialog and logout.')
            self.aps.be.button(ui_name=self.aps.el['button xclose'], section=self.aps.el['text title']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
