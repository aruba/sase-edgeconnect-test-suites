import pytest
from api.common.gms_dependency import *
import re

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.removefromorchandaccount,
    pytest.mark.test_remove_from_orch_and_account_function
]
class TestRemoveFromOrchAndAccountFunction(unittest.TestCase):
    """
    Verify remove from orchstrator and account page's function
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu() 
        gms_appliances_rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.appliance_a = ApMgmGlobals.getApplianceByIndex('A')
        app_rest_a = [x for x in gms_appliances_rest if x['hostName'].upper() == self.appliance_a['name'].upper()][0]     
        self.ne = app_rest_a['nePk']
        self.step.genStep("get the app rest:%s" % self.ne)
        self.group = app_rest_a['groupId']

    def test_RemoveFromOrchAndAccountFunction(self):
        self.tree = DynaTree()
        self.appliance_1 = self.appliance_a['mgmt_addr'] + ' ' + '(' + self.appliance_a['name'].upper() + ')'
        self.step.genStep("Select a appliance(%s) in the tree." % self.appliance_1)
        self.tree.select(self.appliance_1)
        
        self.report = RemoveFromOrchAndAccount()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
        self.step.genStep("get the value and input the data into code")
        get_info = self.report.be.icon(attr=self.report.el['icon info_page'],ignore_hidden=True).text
        self.step.genInfo("get the data:%s" % get_info)
        code_data = re.findall(r"\d{4}",get_info)[1]
        self.report.be.inputbox(ui_name=self.report.el['inputbox code'],section=self.report.el['section title']).set(code_data)
        self.report.be.button(ui_name=self.report.el['button def_delete'],section=self.report.el['section title']).click(3)
        self.report.be.button(ui_name=self.report.el['button def_delete'],section=self.report.be.icon(attr=self.report.el['icon whole_page'],num=2).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text apply']).is_displayed())
        time.sleep(10)

        self.step.genStep("get the result from ocehstrator")
        app_status = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("get the data:%s" % app_status)
        or_data =[x['nePk'] for x in app_status]
        assert_true(self.ne not in or_data)
        
        self.step.genStep("get the result from appliance")
        app_get = applianceGet(RestURL.GMS_REACHABILITY,other_app = 'no')
        assert_equal({}, app_get)

        time.sleep(30)
        self.step.genStep("verify the status under tree")
        appname = self.tree.getAppliances()
        assert_true( self.appliance_a['name'].upper() not in appname)
        
    def tearDown(self):
        try:
            add_app = {"groupId":self.group,"username":self.appliance_a['login'],"password":self.appliance_a['password'],"IP":self.appliance_a['mgmt_addr'],"webProtocolType":3,"networkRole":''}
            postGmsRestSession(GmsRestURL.APPLIANCE_NEW,add_app)
            time.sleep(30)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
        
        
        
        
