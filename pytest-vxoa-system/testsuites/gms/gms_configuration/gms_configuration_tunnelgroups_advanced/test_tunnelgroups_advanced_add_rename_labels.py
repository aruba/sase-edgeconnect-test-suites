import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms_configuration_tunnelgroups_advanced,
    pytest.mark.test_tunnelgroups_advanced_add_rename_labels
]
class TestTunnelgroupsAdvancedAddRenameLables(unittest.TestCase):
    """
    sel-1028:Add/rename Labels from Orchestrator
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.hostnames = [x['hostName'].upper() for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        
    def __verifyGmsAppliancedata(self):
        gmsrest = GmsRest()
        wan_labels = gmsrest.getWANLabels(False)
        lan_labels = gmsrest.getLANLabels(False)
        gms_wan_lan = {'lan':lan_labels,'wan':wan_labels}
        
        self.step.genStep("Verify the new label has been added into /interfaceLabels  on appliance.")
        loops=5
        interval=20
        for i in range(loops):
            try: 
                for hn in self.hostnames:
                    rest = applianceGetByIndex(RestURL.INTERFACES_LABELS, hn[-1])
                    assert_equal(rest,gms_wan_lan)
                break
            except Exception as e:
                self.step.genWarning("Exception: %s" % e)
            finally:
                time.sleep(interval)
          
    def test_tunnelgroupsAdvancedAddRenameLables(self):
        self.step.genStep("Add a label in GMS-Interface labels, save and push the label to appliances")
        self.wan_name = genRandomChar('alphabet', 8)
        self.lan_name = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.wan_name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.lan_name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        
        self.__verifyGmsAppliancedata()
                    
        self.step.genStep("Rename a label in GMS-Interface labels, save and push the label to appliances")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.wan_name_up = genRandomChar('alphabet', 8)
        self.lan_name_up = genRandomChar('alphabet', 8)
        self.lb.lb_tb.set(row =self.wan_name,value ={self.lb.el['table label']:self.wan_name_up})
        self.lb.lb_tb.set(row =self.lan_name,value ={self.lb.el['table label']:self.lan_name_up})
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close'],ignore_hidden=True).xpath).click(2)
        
        self.__verifyGmsAppliancedata()
        
    def tearDown(self):
        try:
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            self.lb.lb_tb.delete(row = self.wan_name_up)
            self.lb.lb_tb.delete(row = self.lan_name_up)
            self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
