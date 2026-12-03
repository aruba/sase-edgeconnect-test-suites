import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_overlays_advanced,
    pytest.mark.test_overlays_advanced_priority
]
class TestOverlayAdvancedPriority(unittest.TestCase):
    """
    sel-1007:Overlay priority
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = BusinessIntentOverlaysTab()
        self.ao = ApplyOverlays()
        self.gmsrest = GmsRest()
        self.hostnames = [x['hostName'].upper() for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
    
    def __configOverlays(self):
        self.step.genStep('Add a new overlay in Business Intent Overlays tab')
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(5)
        self.step.genStep('Add a new overlay in Business Intent Overlays tab')
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['text def_overly_name']).click()
        self.olname = genRandomChar(str_type="alphabet",length=8)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(self.olname)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click(1)
        self.report.waitWaitingDialogInvisiable()
        time.sleep(5)
        self.step.genStep('Configure the new overlay and save')
        self.report.be.select(ui_name=self.report.el['select def_match_traffic']).set('LAN Port')
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic']).set(self.drive_data['lan_labels'][1])
        for wan_label in self.drive_data['wan_labels']:
            self.report.be.checkbox(ui_name=wan_label, section=self.report.be.icon(attr=self.report.el['icon pri_wan_list']).xpath, num=1).set(True)
        save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'])
        save_btn.loc.location_once_scrolled_into_view
        save_btn.click(1)
        self.report.waitWaitingDialogInvisiable()
    
    def __applyOverlays(self):
        self.step.genStep('Apply the overlay to all appliances')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        self.menu.open(self.ao.menu_nav[0], self.ao.menu_nav[1])
        self.ao.be.checkbox(ui_name=self.olname,section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).set(True)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.be.icon(attr=self.ao.el['icon app_remove']).xpath).click(1)
        self.ao.be.button(ui_name=self.ao.el['button apply'],section=self.ao.el['text sub_title']).click(1)
        self.report.waitWaitingDialogInvisiable()
        
    def __verifypriority(self,map_name):
        for hn in self.hostnames:
            policy_rest = applianceGetByIndex(map_name, hn[-1])
            active_map = policy_rest['options']['activeMap']
            prio = sorted(policy_rest['data'][active_map]['prio'].keys())
            prio.remove("65535")
            self.step.genInfo('prio====: %s' % prio)
            for i, pri in enumerate(prio):
                self.step.genInfo('[%s] Comment: rules====: %s' % (hn, policy_rest['data'][active_map]['prio'][pri]['comment'].split()[0]))
                assert_equal(policy_rest['data'][active_map]['prio'][pri]['comment'].split()[0], self.overlay_list[i])
    
    def __verifyRoutePolicies(self):
        self.step.genStep('Verify the Route Policy have the new priority')
        map_name = RestURL.ROUTE_MAPS
        self.__verifypriority(map_name)      
        
    def __verifyQoSPolicies(self):
        self.step.genStep('Verify the Qos Policy have the new priority')
        map_name = RestURL.QOS_MAPS
        self.__verifypriority(map_name) 
        
    def test_OverlayAdvancedPriority(self):
        self.__configOverlays()
        self.__applyOverlays()
        self.__configOverlays()
        self.__applyOverlays()
        
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(3)
        self.overlay_list = self.report.be.select(ui_name=self.report.el['select overlays'], section=self.report.el['text def_overly_name']).options
        self.step.genInfo('self.overlay_list====: %s' % self.overlay_list)
        
        self.__verifyRoutePolicies()
        self.__verifyQoSPolicies()
        
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(3)
        self.report.be.icon(attr=self.report.el['icon move_up'], section=self.report.be.icon(attr=self.report.el['icon overlaysleftmenu'],ignore_hidden=True).xpath).click(1)
        save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'])
        save_btn.loc.location_once_scrolled_into_view
        save_btn.click(1)
        
        time.sleep(100)
        
        self.overlay_list = self.report.be.select(ui_name=self.report.el['select overlays'], section=self.report.el['text def_overly_name']).options
        self.step.genInfo('self.overlay_list====: %s' % self.overlay_list)
        
        self.__verifyRoutePolicies()
        self.__verifyQoSPolicies()
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
