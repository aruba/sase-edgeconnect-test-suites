import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_check_default
]
class TestConfigRoutesTabCheckDefault(unittest.TestCase):
    """
    Vxoa-41739:   Check Routes in ALL tab for Appliance
                Subnet Sharing is ON
                Automatically Advertise local LAN/WAN subnets
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_config_routestab_check_default(self):
        self.page = ConfRoutesTab()        
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(True)
        self.step.genStep("set the automatically  Advertise local LAN/WAN subnets as True")
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_add_local']).set(True)
        
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(5)
        self.step.genStep('get the table data and compare with restapi')
        self.page.be.button(ui_name=self.page.el['button refresh']).click(5)
        tb_data = self.page.tb.data(columns=[self.page.el['table edit'],self.page.el['table type'],self.page.el['table metric'],""],included=False)
        rest_apply_data =  self.page.parseRoutesTbRest(applianceGet(RestURL.SUBNETS3_ALL,other_app = 'no'))
        self.step.genInfo("Ui data:%s, rest data:%s" %(tb_data,rest_apply_data))
        assert_true(assertRecordsEqual(tb_data,rest_apply_data))
        
        type_data = self.page.tb.data(columns=[self.page.el['table adver_peers']],included=True)
        assert_true(['Ecorg, BGP, OSPF'] in type_data)
        
    def tearDown(self):
        try:
            self.page.be.checkbox(ui_name=self.page.el['checkbox def_add_local']).set(False)
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        

    
        
    
