import lab_credentials
import pytest
from api.common.globals import ApMgmGlobals
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.bgptab,
    pytest.mark.test_bgptab_refresh
]
class TestBgpTabRefresh(unittest.TestCase):
    """
    Verify the refresh button of BGP page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def verifydata(self,other_app='no'):
        temp=[]
        get_rest = applianceGet(RestURL.BGP_CONFIG, other_app)
        if other_app == 'no':
            sp = ApMgmGlobals.getAppliance()
        else:
            sp = ApMgmGlobals.getOtherAppliance()
        if get_rest['enable'] == True:
            result = 'Yes'
        else:
            result = 'No'
        temp.append([str(sp['name'].upper()),result,str(get_rest['asn']),get_rest['rtr_id']])
        return temp

    def test_BgptabRefresh(self):
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.spsessions[0].execute("bgp disable")
        self.spsessions[0].execute(("bgp router-id " + lab_credentials.get('ip_0013')))
        self.spsessions[0].execute("bgp enable")
        
        time.sleep(5)
        self.report = BgpTab()
        self.tree = DynaTree()
        self.exp_msg = self.report.be.el['common_element']['text fail_to_get_data'] % self.sps[1]['name'].upper()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

        self.step.genStep('Sleep 2 minutes and verify the refresh message.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

        time.sleep(120)
        assert_equal(self.report.be.icon(attr=self.report.el['icon refresh_min_msg']).text, '2 mins')

        self.step.genStep('Verify the UI report data is consistent with Rest API.')
        self.tree.select(self.tree.el['link tree_root'])
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table appliance_name'],self.report.el['table enable_bgp'],self.report.el['table au_system'],self.report.el['table route_id']])
        ui_rep_orig = self.ui_rep

        self.step.genInfo("get the data :%s" % self.verifydata(other_app='no'))
        
        a_result = self.verifydata(other_app='no')[0]
        b_result = self.verifydata(other_app='yes')[0]
        self.step.genInfo("get the data about a:%s , about b:%s" % (a_result,b_result))
        self.ap_rst =[a_result,b_result]
        
        self.step.genInfo('GMS UI report data: %s, GMS rest data: %s.' % (self.ui_rep, self.ap_rst))
        assert_true(assertRecordsEqual(self.ui_rep, self.ap_rst))
        
        #Reboot appliance B.
        self.tree.disselect(self.tree.el['link tree_root'])
        self.step.genStep('Reboot appliance "%s (%s)".' % (self.sps[1]['mgmt_addr'], self.sps[1]['name'].upper()))
        self.tree.select("%s (%s)" % (self.sps[1]['mgmt_addr'], self.sps[1]['name'].upper()))
        self.report.waitProgressBarInvisiable()
        rs = RebootShutdown()
        self.menu.open(rs.menu_nav[0],rs.menu_nav[1])

        rs.be.radiobutton(ui_name=rs.el['radiobutton def_reboot'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'],section=rs.el['section alert_dialog']).click()
        rs.be.button(ui_name=rs.el['button def_reboot_now'], section=rs.el['section confirm_dialog']).click(2)
        self.tree.select(self.tree.el['link tree_root'])
        self.report.waitProgressBarInvisiable()
        
        self.step.genStep('Click on "%s" button and verify warning message "%s" is displayed.' % (self.report.el['button def_refresh'],self.exp_msg))
        for i in range(10):
            self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
            self.report.waitProgressBarInvisiable()
            msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
            if msg_bar.is_displayed():
                act_msg = msg_bar.text
                self.step.genInfo('Exp msg: %s, act msg: %s.' % (self.exp_msg, act_msg))
                assert_equal(self.exp_msg, act_msg)
                break
            time.sleep(3)
        if i == 9: assert_true(False, 'Msg "%s" is not displayed.' % self.exp_msg)

        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        #Verify the appliance B data is removed from APP UI report.
        self.step.genStep('Verify "%s (%s) data is removed from APP UI report."' % (self.sps[1]['mgmt_addr'], self.sps[1]['name'].upper()))
        exp_app_ui_rep = [x for x in ui_rep_orig if self.sps[1]['name'].upper() not in x]
        act_app_ui_rep = self.report.tb.data(columns=[self.report.el['table appliance_name'],self.report.el['table enable_bgp'],self.report.el['table au_system'],self.report.el['table route_id']])
        self.step.genInfo('Exp app report: %s, act app report: %s.' % (exp_app_ui_rep, act_app_ui_rep))
        assert_true(assertRecordsEqual(exp_app_ui_rep, act_app_ui_rep))
        
        #Click on "Refresh" button again.
        time.sleep(100)
        self.step.genStep('Click on "Refresh" button again.')
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(1)
        self.report.waitProgressBarInvisiable()
        
        self.step.genStep('Verify the GMS UI report data is consistent with the original data.')
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table appliance_name'],self.report.el['table enable_bgp'],self.report.el['table au_system'],self.report.el['table route_id']])
        self.step.genInfo('Current GMS UI report: %s, original GMS UI report: %s.' % (self.ui_rep, ui_rep_orig))
        assert_true(assertRecordsEqual(self.ui_rep, ui_rep_orig))

    def tearDown(self):
        try:
            if self.spsession[1]:
                session.waitForAppliancesToReboot([self.spsession[1]])
                self.spsession[1].close()
                time.sleep(30)
            self.spsessions[0].execute("bgp disable")
            self.spsessions[0].execute(("bgp router-id 0.0.0.0"))
            self.spsessions[0].close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
