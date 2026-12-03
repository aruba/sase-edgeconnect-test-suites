import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.dns,
    pytest.mark.test_dns_monitoruser,
    pytest.mark.monitoruser
]
class TestDnsMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Administration-DNS page
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_DnsMonitorUser(self):
        dns = AdminDns()
        el = dns.be.el['vxoa_admin_dns']
        self.step.genStep("Input DNS and domain name.")
        self.ips = genIpAddr(3)
        self.domain_list = [genRandomChar('alphabet',8)]
        dns.be.inputbox(ui_name=el['inputbox def_ns_pri_dns'],axes='following-sibling').set(self.ips[0])
        dns.be.inputbox(ui_name=el['inputbox def_ns_sec_dns'],axes='following-sibling').set(self.ips[1])
        dns.be.inputbox(ui_name=el['inputbox def_ns_ter_dns'],axes='following-sibling').set(self.ips[2])
        dns.be.button(ui_name=el['button def_add']).click(1)
        dns.tb.set(value=self.domain_list)
        time.sleep(1)
        dns.be.button(ui_name=el['button apply']).click(1)
        dns.be.wait(10).until(dns.be.ec.invisibility_of_element_located(dns.be.icon(attr=dns.be.el['common_element']['icon wait_dialog'],comment='Waiting Dialog').xpath))
        self.step.genStep("Verify the error message is displayed.")
        assert_true(dns.be.text(ui_name=el['text monitor_error_msg']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            spsession = ApplianceSession(ApMgmGlobals().getAppliance())
            for ip in self.ips:
                spsession.execute("no ip name-server %s" % ip)
            for d in self.domain_list:
                spsession.execute("no ip domain-list %s" % d)
            spsession.close()
