import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_verify_deploy_proflie
]
class TestInterfaceLabelsVerifyDeployProfile(unittest.TestCase):
    """
    Verify deployment profiles used interface labels , it can be deleted
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.tg = TemplateGroups()
        self.lb = InterfaceLabels()
        self.dp = DeploymentProfiles()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
    def test_interfacelabels_verify_deploy_profile(self):
        self.step.genStep("add a new label")
        self.lanname = genRandomChar('alphabet', 8)
        self.wanname = genRandomChar('alphabet', 10)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.lanname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.wanname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(2)
        
        self.step.genStep("open deployment profiles page and run")
        self.menu.open(self.dp.menu_nav[0],self.dp.menu_nav[1])
        
        self.step.genStep("add a new deployment profiles")
        self.dp.addProfile(genRandomChar('alphabet', 8))
        
        assert_true(self.lanname in self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon lan_dialog'],ignore_hidden=True).xpath, num=2).options)
        assert_true(self.wanname in self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon wan_dialog'],ignore_hidden=True).xpath, num=1).options)
        
        self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon lan_dialog'],ignore_hidden=True).xpath, num=2).set(self.lanname)
        self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon wan_dialog'],ignore_hidden=True).xpath, num=1).set(self.wanname)

        self.dp.be.button(ui_name=self.dp.el['button save'],section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
        self.dp.waitWaitingDialogInvisiable()
        
        self.step.genStep("reopen interface labels page and delete the data")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.lb_tb.delete(row = self.lanname)
        self.lb.lb_tb.delete(row = self.wanname)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon save_dialog'],ignore_hidden=True).xpath).click(2)
        self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)

        self.step.genStep("turn to the page to deployment proflies")
        assert_true(self.lanname not in self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon lan_dialog'],ignore_hidden=True).xpath, num=2).options)
        assert_true(self.wanname not in self.dp.be.select(section=self.dp.be.icon(attr=self.dp.el['icon wan_dialog'],ignore_hidden=True).xpath, num=1).options)
       
        self.step.genStep("delete the profiles name for first created")
        self.dp.delProfile()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
