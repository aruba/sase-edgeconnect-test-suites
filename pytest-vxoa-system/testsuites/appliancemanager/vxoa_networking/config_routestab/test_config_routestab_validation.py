import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.config_routestab,
    pytest.mark.test_config_routestab_validation
]
class TestConfigRoutesTabValidation(unittest.TestCase):
    """
    Verify the validation of 'Configuration - bgp' page.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_ConfigRoutesTabValidation(self):
        self.page = ConfRoutesTab()
        self.cmd1 = "%s.%s.%s.0/24" % (random.randint(1,126),random.randint(0,255),random.randint(0,255))
        self.mgmt_nexthop = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        large_neg = random.randint(101,200)
        less_neg = random.randint(-100,-1)
        self.num = genRandomChar(str_type = "alphabet",length=6)
        self.char = genRandomChar("spec_char", 8)
        right_metric = random.randint(0,100)
        large_mask = random.randint(33,600)
        invlid_large_mask = (lab_credentials.get('ip_0037') + '/%s') % large_mask
        
        self.step.genStep('verify the Metric for automatically added routes')
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(str(large_neg) +'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text large']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(less_neg)
        assert_true(self.page.be.text(ui_name=self.page.el['text less']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set("")
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_metric']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(self.char)
        assert_true(self.page.be.text(ui_name=self.page.el['text less']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_metric']).set(right_metric)
        
        self.step.genStep("verify the checkbox about Used shared subnet information")
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(False)
        assert_true(self.page.be.text(ui_name=self.page.el['text no_subnet']).is_displayed())
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_auto_subnet']).set(True)
        
        self.step.genStep("add route to verify the subnet and next hop")
        self.page.be.button(ui_name=self.page.el['button def_add_route']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(">+(?>`:/"+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text mask_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set((lab_credentials.get('ip_0013'))+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(""+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set((lab_credentials.get('ip_2415') + "/")+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text mask_zero']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(invlid_large_mask)
        assert_true(self.page.be.icon(attr=self.page.be.el['common_element']['icon global_msg']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_subnet'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).set(self.cmd1)
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set('192.168'+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_hop']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set('test####'+'\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_num_hop']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_next_hop'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath,num=2).set(self.mgmt_nexthop)

        self.page.be.button(ui_name=self.page.el['button p_close'],section=self.page.be.icon(attr=self.page.el['icon add_route']).xpath).click(1)


    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
    
        
        
        


        
