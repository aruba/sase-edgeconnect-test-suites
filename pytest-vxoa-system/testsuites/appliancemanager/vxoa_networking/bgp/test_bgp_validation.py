import pytest
import lab_credentials
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.bgp,
    pytest.mark.test_bgp_validation
]
class TestBgpValidation(unittest.TestCase):
    """
    Verify the validation of 'Configuration - bgp' page.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_BgpValidation(self):
        self.page = ConfBgp()
        self.num = genRandomChar(str_type = "alphabet",length=6)
        self.right_num = random.randint(1,65535)
        asn = random.randint(11,3999)
        seg = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        ip = "%s.%s.%s.%s" % (random.randint(1,126), random.randint(1,254), random.randint(1,254),random.randint(1,254))
        metric = random.randint(1,2147482648)
        password = lab_credentials.get('test_user_password_prefix') + genRandomChar('alphabet',5)
        as_count = random.randint(0,10)
        neg_as = negValue(valid_type="number", valid_range=[0,10])
        neg_vals = negValue(valid_type="number", valid_range=[0,4294967295])
        neg_num = negValue(valid_type="number", valid_range=[0,65535])

        self.step.genStep('verify the Autonomous System and route ID')
        self.el_section = self.page.be.icon(attr=self.page.el['icon page_content']).xpath
        self.page.be.switch(ui_name=self.page.el['switch def_enable'],section=self.el_section).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(seg)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_system'],section=self.el_section).set(self.num)
        assert_true(self.page.be.text(ui_name=self.page.el['text asn_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_system'],section=self.el_section).set("")
        assert_true(self.page.be.text(ui_name=self.page.el['text asn_empty']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_system']).set(self.right_num)
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(self.num)
        assert_true(self.page.be.text(ui_name=self.page.el['text ip_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set("")
        assert_true(self.page.be.text(ui_name=self.page.el['text route_empty']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_route'],section=self.el_section).set(seg)

        self.step.genStep('open the add section and validate peer ip,')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(5)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section p_add']).set(self.num)
        assert_true(self.page.be.text(ui_name=self.page.el['text ip_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_ip'],section=self.page.el['section p_add']).set(ip)
        
        for neg in neg_vals:
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section p_add'],num=2).set(neg)
            assert_true(self.page.be.text(ui_name=self.page.el['text asn_error']).is_displayed())
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_local'],section=self.page.el['section p_add'],num=3).set(neg)
            assert_true(self.page.be.text(ui_name=self.page.el['text local_error']).is_displayed())
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_med'],section=self.page.el['section p_add'],num=4).set(neg)
            assert_true(self.page.be.text(ui_name=self.page.el['text med_error']).is_displayed())
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_input_metric'],section=self.page.el['section p_add'],num=6).set(neg)
            assert_true(self.page.be.text(ui_name=self.page.el['text input_error']).is_displayed())
        
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_asn'],section=self.page.el['section p_add'],num=2).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_local'],section=self.page.el['section p_add'],num=3).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_med'],section=self.page.el['section p_add'],num=4).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_input_metric'],section=self.page.el['section p_add'],num=6).set(asn)

        self.step.genStep('validate AS Prepend Count,Keep Alive Timer,Hold Timer')
        for as_data in neg_as:
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_as'],section=self.page.el['section p_add'],num=5).set(as_data)
            assert_true(self.page.be.text(ui_name=self.page.el['text as_count_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_as'],section=self.page.el['section p_add'],num=5).set(as_count)

        for mi in neg_num:
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_keep'],section=self.page.el['section p_add'],num=7).set(mi)
            assert_true(self.page.be.text(ui_name=self.page.el['text keep_error']).is_displayed())
            self.page.be.inputbox(ui_name=self.page.el['inputbox p_hold'],section=self.page.el['section p_add'],num=8).set(mi)
            assert_true(self.page.be.text(ui_name=self.page.el['text hold_error']).is_displayed())

        self.page.be.inputbox(ui_name=self.page.el['inputbox p_keep'],section=self.page.el['section p_add'],num=7).set(asn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_hold'],section=self.page.el['section p_add'],num=8).set(asn)

        self.step.genStep("validate the password")
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_enable_pass'],section=self.page.el['section p_add']).set(True)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_pass'],section=self.page.el['section p_add']).set(password)
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_con_pass'],section=self.page.el['section p_add'],num=2).set(asn)
        assert_true(self.page.be.text(ui_name=self.page.el['text pass_error']).is_displayed())
        self.page.be.inputbox(ui_name=self.page.el['inputbox p_pass'],section=self.page.el['section p_add']).set("" + '\ue007')
        assert_true(self.page.be.text(ui_name=self.page.el['text pass_empty']).is_displayed())
        
        self.page.be.checkbox(ui_name=self.page.el['checkbox p_enable_pass'],section=self.page.el['section p_add']).set(False)
        self.page.be.button(ui_name=self.page.el['button p_close'],section=self.page.el['section p_add']).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
