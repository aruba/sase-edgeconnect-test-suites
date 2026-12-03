import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.removefromorch,
    pytest.mark.test_remove_from_orch_function
]
class TestRemoveFromOrchFunction(unittest.TestCase):
    """
    Verify remove from orchstrator page's function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu() 
        gms_appliances_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.appliance_a = ApMgmGlobals.getApplianceByIndex('A')
        app_rest_a = [x for x in gms_appliances_rest if x['hostName'].upper() == self.appliance_a['name'].upper()][0]     
        self.group = app_rest_a['groupId']
        self.ne = app_rest_a['nePk']

    def test_RemoveFromOrchFunction(self):
        self.tree = DynaTree()
        self.appliance_1 = self.appliance_a ['mgmt_addr'] + ' ' + '(' + self.appliance_a ['name'].upper() + ')'
        self.step.genStep("Select a appliance(%s) in the tree." % self.appliance_1)
        self.tree.select(self.appliance_1)
        
        self.report = RemoveFromOrch()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.report.be.button(ui_name=self.report.el['button def_delete'],section=self.report.el['section title']).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text apply']).is_displayed())
        
        app_get = list(applianceGet(RestURL.GMS_REACHABILITY,other_app = 'no').values())
        result = app_get[0]['https']
        assert_equal('Reachable', result)
        
        gms_get = list(getGmsRestSession(GmsRestURL.REACHABILITY_APPLIANCE_ID % self.ne).values())
        gms_result = gms_get[0]['https']
        assert_equal('Reachable', gms_result)

        time.sleep(30)
        self.step.genStep("verify the status under tree")
        appname = self.tree.getAppliances()
        assert_true( self.appliance_a['name'].upper() not in appname)

    def tearDown(self):
        try:
            add_app = {"groupId":self.group,"username":self.appliance_a['login'],"password":self.appliance_a['password'],"IP":self.appliance_a ['mgmt_addr'],"webProtocolType":3,"networkRole":''}
            postGmsRestSession(GmsRestURL.APPLIANCE_NEW,add_app)
            time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
