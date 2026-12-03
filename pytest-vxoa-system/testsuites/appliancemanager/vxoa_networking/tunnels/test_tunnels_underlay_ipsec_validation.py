import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_ipsec_validation
]
class TestTunnelsUnderlayIpsecValidation(unittest.TestCase):
    """
    Validations for underlay tunnel with 'ipsec' page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()

    def test_tunnels_underlay_ipsec_validation(self):
        self.step.genStep("add a new tunnel then modify and validate")
        self.sp1 = ApMgmGlobals.getAppliance()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        as_count = random.randint(1,50)
        new_loss = random.randint(0,10)
        new_retry = random.randint(4,60)
        large_loss = random.randint(70,6555)
        new_latency = random.randint(0,65355)
        invalid_latency = random.randint(65356,70000)
        new_udp = random.randint(1,1024)
        neg_as = random.randint(1,4000)
        retry_data = random.randint(61,8000)
        fast_data = random.randint(65536,70000)
        pass_key = genRandomChar(str_type = "alphabet",length=8)
        local_ip = self.tb_para["SP1_APPIP"]
        self.remote_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.again_ip = "%s.%s.%s.%s" % (random.randint(1,126),random.randint(0,255),random.randint(0,255),random.randint(0,255))
        self.alias_name = genRandomChar(str_type = "alphabet",length=6)
        self.name = genRandomChar(str_type = "alphabet",length=8)
        self.page.be.button(ui_name=self.page.el['button def_underlay']).click(3)
        self.page.be.button(ui_name=self.page.el['button def_add_tunnel']).click(5)
        self.el_section=self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden=True).xpath

        self.page.be.select(ui_name=self.page.el['select u_mode'],section=self.el_section).set(self.drive_data['un_mode'][2])
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text no_tunnel'],section=self.el_section).is_displayed())
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_alias'],section=self.el_section,num=1).set(self.alias_name)
        self.step.genStep("set invalid data into local ip")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set("66666")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text error_local'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text error_local'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(self.remote_ip)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text no_belong_local'],section=self.el_section).is_displayed())
        
        self.step.genStep("enter the right local ip and remote ip and then validate next")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_local'],section=self.el_section,num=2).set(local_ip)
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_remote'],section=self.el_section,num=3).set(self.remote_ip)
        
        self.step.genStep("validate Min BW Kbps")
        self.page.be.inputbox(section=self.page.el['text general'],num=9,comment = "Min BW Kbps").set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_min'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text general'],num=9,comment = "Min BW Kbps").set("4001")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_min'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text general'],num=9,comment = "Min BW Kbps").set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_min'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text general'],num=9,comment = "Min BW Kbps").set(neg_as)
        
        self.step.genStep("validate Retry Count")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_retry_count'],section=self.el_section).set(retry_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_retry'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_retry_count'],section=self.el_section).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_retry'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_retry_count'],section=self.el_section).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_retry'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_retry_count'],section=self.el_section).set(new_retry)
        
        self.step.genStep("validate latency")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_latency'],section=self.el_section).set(invalid_latency)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_latency'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_latency'],section=self.el_section).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_latency'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_latency'],section=self.el_section).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_latency'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_latency'],section=self.el_section).set(new_latency)
        
        self.step.genStep("validate Loss")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_loss'],section=self.el_section,num=2).set(large_loss)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_loss'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_loss'],section=self.el_section,num=2).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_loss'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_loss'],section=self.el_section,num=2).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_loss'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_loss'],section=self.el_section,num=2).set(new_loss)
        
        self.step.genStep("validate Jitter")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_jitter'],section=self.el_section,num=3).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_jitter'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_jitter'],section=self.el_section,num=3).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_jitter'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_jitter'],section=self.el_section,num=3).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_jitter'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_jitter'],section=self.el_section,num=3).set(large_loss)
        
        self.step.genStep("validate Fastfail Wait-time Base Offset")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_offset'],section=self.el_section,num=4).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_fast'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_offset'],section=self.el_section,num=4).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_fast'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_offset'],section=self.el_section,num=4).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_fast'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_offset'],section=self.el_section,num=4).set(large_loss)
        
        self.step.genStep("validate Fastfail RTT Multiplication Factor")
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_mul'],section=self.el_section,num=5).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_fast_rtt'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_mul'],section=self.el_section,num=5).set(self.name)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text invalid_fast_rtt'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_mul'],section=self.el_section,num=5).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_fast_rtt'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox u_fas_mul'],section=self.el_section,num=5).set(large_loss)
        
        
        self.page.be.button(ui_name=self.page.el['button i_ike'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_key'],section=self.el_section).set(pass_key)

        alart_option = self.page.be.select(ui_name=self.page.el['select i_alg'],section=self.el_section).options
        assert_true(assertRecordsEqual(alart_option,self.drive_data['authent']))
        
        Encryption_option = self.page.be.select(ui_name=self.page.el['select i_en'],section=self.el_section,num=2).options
        assert_true(assertRecordsEqual(Encryption_option,self.drive_data['encry']))
        
        diff_option = self.page.be.select(ui_name=self.page.el['select i_diff'],section=self.el_section,num=3).options
        assert_true(assertRecordsEqual(diff_option,self.drive_data['ip_diff_group']))

        self.step.genStep("valiate the lifetime")
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_lifetime'],section=self.el_section).set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_lifetime'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_lifetime'],section=self.el_section).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_lifetime'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_lifetime'],section=self.el_section).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_lifetime'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox i_lifetime'],section=self.el_section).set(new_latency)
        
        self.step.genStep("valiate the Delay time")
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs').set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text delay_num'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs').set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_delay_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs').set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_delay_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs').set(new_latency)
        
        self.step.genStep("valiate the  Delay retry count")
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs',num=2).set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_retry_count'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs',num=2).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_retry_count'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs',num=2).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_retry_count'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['text i_dead'],comment='Secs',num=2).set(new_latency)
        
        self.step.genStep("validate the ike identifier")
        self.page.be.inputbox(section=self.page.el['inputbox i_ident']).set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_ike_ident'],section=self.el_section).is_displayed())
        self.page.be.inputbox(section=self.page.el['inputbox i_ident']).set("")
        
        phase_option = self.page.be.select(ui_name=self.page.el['select i_phase'],section=self.el_section,num=5).options
        assert_true(assertRecordsEqual(phase_option,self.drive_data['phase']))
        
        ike_option = self.page.be.select(ui_name=self.page.el['inputbox i_ident']).options
        assert_true(assertRecordsEqual(ike_option,self.drive_data['ike']))

        self.page.be.button(ui_name=self.page.el['button p_ipsec'],section=self.el_section).click(3)
        ipsec_alart_option = self.page.be.select(section=self.page.el['text p_ipsec'],ui_name=self.page.el['select p_alg'],ignore_hidden=True,num=1).options
        assert_true(assertRecordsEqual(ipsec_alart_option,self.drive_data['authent']))
        
        ipsec_Encryption_option = self.page.be.select(section=self.page.el['text p_ipsec'],ui_name=self.page.el['select p_enc'],ignore_hidden=True,num=2).options
        assert_true(assertRecordsEqual(ipsec_Encryption_option,self.drive_data['ip_ipsec_encry']))
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_min'],section=self.el_section).set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_ipsec_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_min'],section=self.el_section).set(fast_data)
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_ipsec_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_min'],section=self.el_section).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_ipsec_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_min'],section=self.el_section).set(retry_data)

        self.page.be.inputbox(ui_name=self.page.el['inputbox p_mega'],section=self.el_section,num=2).set("test/")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text num_mega_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_mega'],section=self.el_section,num=2).set("")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text empty_ipsec_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_mega'],section=self.el_section,num=2).set("89797987987897979987987")
        self.page.be.button(ui_name=self.page.el['button save'],section=self.el_section).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text large_mega_time'],section=self.el_section).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_mega'],section=self.el_section,num=2).set(large_loss)
        
        ipsec_group = self.page.be.select(section=self.page.el['text p_ipsec'],ui_name=self.page.el['select p_perfect'],ignore_hidden=True).options
        assert_true(assertRecordsEqual(ipsec_group,self.drive_data['ip_perfect_group']))
        
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.el_section).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
    
        
        
        
        
        
        
        
        
