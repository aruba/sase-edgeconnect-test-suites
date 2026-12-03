"""
Template for Confidence Based Domain Name Prioritization Feature
"""
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
import re

class SystemConfidenceBasedDNSPrioritizationTemp(SystemVxoaVRFTemp, FlowsHelpers, object):
    """
    This is a template for Confidence Based Domain Name Prioritization Feature

    author: Nithya Veluswamy
    Category/group: DNS
    Feature:Confidence Based Domsin Name Prioritization
    Supported version: <redacted-ip>
    """
    def init(self):
        pass

    def setUp(self):
        self.vrf_init()
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[2]
        self.spsessions = self.allspsessions
        testbedname = os.environ['PYUNIT_TESTBED']
        self.tgs = createSpecificTgInfos(["TGA2", "TGC2"],'full')
        self.tga2_session = self.tgs[0]['tgsess']
        self.tgc2_session = self.tgs[1]['tgsess']
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.src_tg_ip = self.tb_params["TGC2-ETH1"]
        self.dest_tg_ip = self.tb_params["TGA2-ETH1"]
        self.ecva_lan2_ip = self.tb_params["ECVA-LAN2"]
        self.ecvc_lan2_ip = self.tb_params["ECVC-LAN2"]
        self.tga2_session.execute(("ip route add 0.0.0.0/0 via %s dev eth1") % self.ecva_lan2_ip)
        self.tgc2_session.execute(("ip route add 0.0.0.0/0 via %s dev eth1") % self.ecvc_lan2_ip)
        self.beyond9420 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0431')))
        self.beyond9520 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0441')))
        self.beyond9600 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0444')))
        self.init()  # Testcase specific init will override this

        self.step.genInfo("Completed Initial setup")


    def verifyCBcache(self,spsession,exp_value):
        """
        Verify Confidence Based DNS Cache Entries

        """
        op1 = spsession.execute("show dns cache")
        self.step.genInfo("show dns cache")
        self.step.genInfo(op1)
        exp_line = "Domain confidence based DNS cache mgmt: "+exp_value
        assert_true(re.search(exp_line,op1),"CB Cache not as expected.exp Value: %s" %exp_line)
        self.step.genInfo("Confidence Based DNS Cache is %s as Expected" % exp_value)

    def verifyTunbugGN(self,spsession,exp_value):
        """
        Verify Tunbug GN Output
        """
        op1 = spsession.execute("tunbug gn")
        exp_line = "nithya.example.com"
        x = re.search(exp_line,op1)
        assert_true(re.search(exp_line, op1), "tunbug output is not as expected.exp Value: %s" %
                    exp_line)

    def verifyTunbugGY(self,spsession):
        """
                Verify Tunbug GY Output
        """

        op2 = spsession.execute("tunbug gy")
        if self.beyond9420:
            x = re.search(r" DNS CB cache update attempted\s+:\s+(\d+)", op2)
        else :
            x = re.search(r" DNS CB cache update attempted\s+:\s+\[(\d+)\]",op2)
        act_value = x.group(1)
        self.step.genInfo(x.group(1))
        assert_true(int(act_value) > 0)

    def verifyMultiDomainName(self,spsession,exp_list):
        """
                Verify Multiple Domains are appended to Cache Entries
        """
        op1 = spsession.execute("tunbug gn")
        for exp_value in exp_list:
            assert_true(re.search(exp_value, op1),"Domain Name Not appended.exp Value: %s" %
                        exp_value)

    def verifyConfidenceValue(self,spsession,domain_name,exp_conf_value):
        """
        Verify Confidence Values
        """
        time.sleep(3)
        op1 = spsession.execute("tunbug gn")
        pattern = domain_name+":\$(.)"
        x = re.search(pattern,op1)
        act_conf_value = x.group(1)
        ascii_act_conf_value = ord(act_conf_value)
        assert_true(exp_conf_value == ascii_act_conf_value, ('Confidence Value not as Expected. '
                                    'Expected Value : %s , Actual Value : %s ie. ord(%s)'
                                     %(exp_conf_value,act_conf_value,act_conf_value)))

        self.step.genInfo('Confidence Value is as Expected. Expected Value : %s , '
                          'Actual Value : %s ie. %s ' % (exp_conf_value, act_conf_value,
                                                         ascii_act_conf_value))

    def createDeleteDomainName(self,domain,uda_name,descr,priority,status,delete=False):
        """:
        Create/Delete Application Definition based on a Domain Names
        """
        self.step.genStep("Add/Delete the new application definition with type Domain Name.")
        domain_name_data = {
            "appType":"3",
            "domain":domain,
            "name":uda_name,
            "description":descr,
            "priority":priority,
            "disabled":status,
            "monitor":False
        }
        if delete == False:
            postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_POST2,domain_name_data)
        else :
            domain_name_data= {"domain":domain}
            postGmsRestSession(GmsRestURL.APP_DEFINITION_DOMAIN_NAME_DELETE2,domain_name_data)

    def VerifyLatestDNSCacheUpdated(self,cache_name):
        """"
        Verify if DNS Cache is Updated
        """
        # Verify Cache is written / Updated
        self.spsessions[0].execute("_spsshell")
        self.spsessions[0].execute(" cd /var/opt/tms/haSync/")
        op = self.spsessions[0].execute(" ls -lrt")
        last_line = op.rsplit('\n')[-2]
        c_name = re.search("\s(.*)\s%s" % cache_name,last_line)
        if c_name.group(0) != None:
            return True
        else:
            return False

    def VerifySeviceActiveRunning(self,service,tg_session):
        op = tg_session.execute( "systemctl status  %s.service" % service)
        self.step.genInfo(" %s Status : %s" % (service,op))
        status = re.search("Active: (active \(\w+\))",op)[1]

        if ("active (running)" == status):
            return True
        else:
            return False

    def tearDown_case(self):
        """ Testcase Teardown"""
        pass

    def tearDown(self):
        """ Template File Teardown """
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.tearDown_case()
            for session in self.spsessions:
                session.close()
            self.tga2_session.close()
            self.tgc2_session.close()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


