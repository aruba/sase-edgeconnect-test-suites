import lab_credentials
import pytest
from api.common.apmgm_dependency import *
import UpgradeAppliance
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_port_forwarding,
    pytest.mark.inbound_port_forwarding_dmz_inline,
    pytest.mark.test_portforwarding_dmz_ilrm_z_stateful_snat_upgrade_819from818,
    pytest.mark.skip()
]
class TestPortForwardingDMZILRMStatefulSnatUpgrade819From818(SystemInboundPortForwardingDmzTemp, TestCase):
    """
    VXOA-45441 - Verify DMZ by upgrading from 8.1.8.X to 8.1.9 release.
    author: lyang
    """
    def init(self):
        self.test_version = (lab_credentials.get('ip_0353') + '_71799')
        self.img_srv = self.drive_data['img_srv'][0]
        # security-mode 3: Stateful + SNAT, 2: Stateful, 0: Allow All, 1: Harden
        self.security_mode = self.security_modes[3]
        self.system_mod = 'inline'
        self.sps_num = 2
        self.final_version = os.environ['VXOA_BRANCH']
        self.image_url = "http://" + self.img_srv + "/builds/latest/%s/image-%s.img"

    def configMode(self):
        # system mode: bridge, inline
        sys_info = getSystemInfo(self.spsessions[self.sps_num])
        if self.system_mod not in sys_info['System Mode']:
            self.changeApplianceMode(sps_num=self.sps_num, tgsession=self.tgsession, dest_mode=self.system_mod)
        else:
            self.configureTG()
        # self.tg_ip is set after config TG
        self.tg_ip = self.tgsession.execute(
            "ip addr show eth2 |grep 'inet ' | sed 's/^.*inet //g'|sed 's#/24.*$##g'")
        self.port_configuration = [
            {
                "srcSubnet": "%s/32" % self.wanem_ip,
                "destSubnet": "%s/32" % self.tg_ip,
                "destPort": "",
                "protocol": "",
                "targetIp": "",
                "targetPort": "",
                "comment": ""
            }
        ]


    def __getCurrentVersion(self):
        """
        Get current appliance version.
        """
        self.spsessions[self.sps_num].close()
        self.spsessions[self.sps_num] = ApplianceSession(self.sps[self.sps_num])
        response = self.spsessions[self.sps_num].execute("show version")
        version = re.findall(r'VXOA ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def __installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        self.step.genInfo(self.spsessions[self.sps_num].execute("image upgrade http://%s/builds/latest/image-%s.img" % (self.img_srv, self.image)))
        self.step.genInfo("Wait for a few minutes.")
        result = session.waitForAppliancesToReboot([self.spsessions[self.sps_num]], unreachableTimeout=300, rebootTimeout=300)
        if not result:
            self.step.genInfo("Upgrade was failed for this reason: %s." % self.spsessions[self.sps_num].execute("show image status"))
        assert_true(result)
        time.sleep(180)

    def systemInboundPortForwardingDMZTemp(self):
        if not self.beyond819:
            self.step.genInfo(
                ("Expected " + lab_credentials.get('ip_0356') + " or higher version"))
            return

        self.configMode()

        self.step.genStep("Upgrade appliance with an earlier version %s using CLI." % self.test_version)
        self.image = self.test_version
        image_url = self.image_url % (self.image, self.image)
        UpgradeAppliance.upgrade_func(self.spsessions[self.sps_num], self.image, image_url)
        time.sleep(180)
        self.step.genStep("Regain appliance session")
        self.spsessions[self.sps_num].close()
        self.spsessions[self.sps_num] = ApplianceSession(self.sps[self.sps_num])

        self.step.genStep("Verify appliance is installed correctly.")
        assert_true(self.test_version in self.__getCurrentVersion())

        self.step.genStep("Upgrade appliance with the latest version vxoa using CLI.")
        self.image = self.final_version
        self.__installImage()

        self.step.genStep("Verify appliance is upgraded to version %s." % self.final_version)
        assert_equal(self.final_version, self.__getCurrentVersion())

        self.configMode()

        self.configure_security_mode(sps_num=self.sps_num)
        self.configure_port_forwarding(nepk=self.b_ne, port_configuration=self.port_configuration)
        self.step.genInfo("Sleep 30s")
        time.sleep(30)
        self.verifyFlowsWithDMZ()

        self.after()

    def tearDown_Case(self):
        self.wanemsession.execute("killall openssl")
        self.tgsession.execute("killall openssl")
        if self.final_version not in self.spsessions[self.sps_num].execute("show version concise"):
            self.step.genStep('Restore all appliances to the final version.')
            UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])


    def test_portforwarding_dmz_ilrm_z_stateful_snat_upgrade_819from818(self):
        self.systemInboundPortForwardingDMZTemp()
