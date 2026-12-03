import lab_credentials
import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.ospf_function,
    pytest.mark.test_ospf_invalidation_main
]
class TestOSPFInvalidationMain(unittest.TestCase):
    """
    VXOA-44675:Invalidation test for OSPF main page.
    author: bdong
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_ospf_invalidation_main(self):
        self.step.genStep('Enable OSPF function.')
        ospf = ConfOspf()
        en_ospf = ospf.be.switch(ui_name=ospf.el['switch enable_ospf'])
        en_ospf.set(True)
        
        self.step.genStep('Enable options of redistributing all kinds routes.')
        main_sec = ospf.be.icon(attr=ospf.el['icon main_sec']).xpath
        ospf.be.checkbox(ui_name=ospf.el['checkbox rbrto_ctn'], section=main_sec).set(True)
        ospf.be.checkbox(ui_name=ospf.el['checkbox rsrto_ctn'], section=main_sec).set(True)
        ospf.be.checkbox(ui_name=ospf.el['checkbox rlrto_ctn'], section=main_sec).set(True)
        
        self.step.genStep('Find all elements need to verify in main page.')
        ipb_router_id = ospf.be.inputbox(ui_name=ospf.el['inputbox router_id_ctn'])
        metric_bgp = ospf.be.inputbox(ui_name=ospf.el['inputbox bgp_metric'], section=ospf.el['checkbox rbrto_ctn'])
        tag_bgp = ospf.be.inputbox(ui_name=ospf.el['inputbox bgp_tag'], section=ospf.el['checkbox rbrto_ctn'])
        metric_spp = ospf.be.inputbox(ui_name=ospf.el['inputbox spp_metric'], section=ospf.el['checkbox rsrto_ctn'])
        tag_spp = ospf.be.inputbox(ui_name=ospf.el['inputbox spp_tag'], section=ospf.el['checkbox rsrto_ctn'], num=2)
        metric_lr = ospf.be.inputbox(ui_name=ospf.el['inputbox lr_metric'], section=ospf.el['checkbox rlrto_ctn'])
        tag_lr = ospf.be.inputbox(ui_name=ospf.el['inputbox lr_tag'], section=ospf.el['checkbox rlrto_ctn'], num=2)
        
        self.step.genStep('Generate test data for all above elements.')
        md5_pwd = genRandomChar(length=12)
        test_dt = []
        test_dt.append([metric_bgp, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_metric']], [genRandomChar(length=2), ospf.el['text err_msg_metric']], [4294967296, ospf.el['text err_msg_metric']]])
        test_dt.append([tag_bgp, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_tag']], [genRandomChar(length=2), ospf.el['text err_msg_tag']], [4294967296, ospf.el['text err_msg_tag']]])
        test_dt.append([metric_spp, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_metric']], [genRandomChar(length=2), ospf.el['text err_msg_metric']], [4294967296, ospf.el['text err_msg_metric']]])
        test_dt.append([tag_spp, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_tag']], [genRandomChar(length=2), ospf.el['text err_msg_tag']], [4294967296, ospf.el['text err_msg_tag']]])
        test_dt.append([metric_lr, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_metric']], [genRandomChar(length=2), ospf.el['text err_msg_metric']], [4294967296, ospf.el['text err_msg_metric']]])
        test_dt.append([tag_lr, random.choice([0, 4294967295]), ['', ospf.el['text err_msg_tag']], [genRandomChar(length=2), ospf.el['text err_msg_tag']], [4294967296, ospf.el['text err_msg_tag']]])
        
        for t_dt in test_dt:
            for dt in t_dt[2:]:
                self.step.genStep('Input invalid test data "{}".'.format(dt[0]))
                t_dt[0].set(str(dt[0]) + '\ue007')
                time.sleep(1.5)
                self.step.genStep('Verify error message "{}" is showed.'.format(dt[1]))
                assert_true(ospf.be.text(ui_name=dt[1]).is_displayed())
                self.step.genStep('Input correct data and verify error message is closed.')
                t_dt[0].set(str(t_dt[1]) + '\ue007')
                time.sleep(1.5)
                assert_false(ospf.be.icon(attr=ospf.be.el['common_element']['icon global_msg']).is_displayed())
                
        td_id = [ipb_router_id, (lab_credentials.get('ip_0013')), [genRandomChar(length=2), ospf.el['text err_msg_router_id']], ['', ospf.el['text err_msg_router_id']], [random.randint(1, 4294967295), ospf.el['text err_msg_router_id']], [('0.0.0.0'), ospf.el['text err_msg_router_id1']], 
                 [(lab_credentials.get('ip_2727')), ospf.el['text err_msg_router_id2']], [(lab_credentials.get('ip_3140')), ospf.el['text err_msg_router_id3']]]
        btn_apply = ospf.be.button(ui_name=ospf.el['button apply_ctn'])
        for dt in td_id[2:]:
                self.step.genStep('Input invalid test data "{}".'.format(dt[0]))
                td_id[0].set(str(dt[0]) + '\ue007')
                btn_apply.click(1.5)
                self.step.genStep('Verify error message "{}" is showed.'.format(dt[1]))
                assert_true(ospf.be.text(ui_name=dt[1]).is_displayed())
                self.step.genStep('Input correct data and verify error message is closed.')
                td_id[0].set(str(td_id[1]) + '\ue007')
                time.sleep(1)
                assert_false(ospf.be.icon(attr=ospf.be.el['common_element']['icon global_msg']).is_displayed())  
                      
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
