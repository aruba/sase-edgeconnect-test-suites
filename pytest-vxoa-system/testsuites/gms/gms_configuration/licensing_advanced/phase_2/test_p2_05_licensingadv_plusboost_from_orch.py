import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.licensing_advanced,
    pytest.mark.test_p2_05_licensingadv_plusboost_from_orch
]
class TestP205LicensingAdvPlusBoostFromOrch(unittest.TestCase):
    """
    GMS-10441 Enable Plus & Boost License from Orchestrator
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_P205LicensingAdvPlusBoostFromOrch(self):
        self.step.genStep('Open Orch License tab')
        menu = Menu()
        lictab = Licensestab()
        menu.open(lictab.menu_nav[0],lictab.menu_nav[1])
        self.step.genStep('Click Edit icon for appliance B')
        spb = ApMgmGlobals.getApplianceByIndex('B')
        lictab.be.inputbox(ui_name=lictab.el['inputbox search'], ignore_hidden=True).set(spb['name'].upper())
        lictab.tb.select(row=1, column=lictab.el['table edit'], click=1)
        self.step.genStep('Enable Plus Boost and apply')
        lictab.be.radiobutton(ui_name=lictab.el['radiobutton no_change'], section=lictab.el['section config_ec'], num=3).set(True)
        lictab.be.checkbox(ui_name=lictab.el['checkbox plus'], section=lictab.el['section config_ec']).set(True)
        lictab.be.checkbox(ui_name=lictab.el['checkbox boost'], section=lictab.el['section config_ec'], num=2).set(True)
        lictab.be.inputbox(ui_name=lictab.el['inputbox bandwidth'], section=lictab.el['section config_ec']).set(200000)
        lictab.be.button(ui_name=lictab.el['button apply'], section=lictab.el['section config_ec']).click(10)
        portal = PortalRest()
        self.step.genStep('Get portal license usage')
        usage = portal.getLicenseUsage(self.drive_data['account'][0])
        self.step.genInfo('License Usage: %s' % usage)
        self.step.genStep('Verify license table data')
        lictab.be.button(ui_name=lictab.el['button def_refresh'], ignore_hidden=True).click(5)
        act_table = lictab.tb.data(columns=[lictab.el['table hostname'],lictab.el['table model'],lictab.el['table base'],lictab.el['table plus'],lictab.el['table boost'],lictab.el['table saas']])
        exp_table = [[spb['name'].upper(), 'EC-V', 'Yes', 'Yes', '200.0 Mbps', 'No']]
        assert_equal(act_table, exp_table)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
