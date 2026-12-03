import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_tcpmss,
    pytest.mark.networking_tcpmss_common,
    pytest.mark.test_tcpmss_mix_mode_between_816_and_817
]
class TestTcpmssMixModeBetween816and817(FlowsHelpers, TestCase):
    """
    VXOA-32008:verify tcp mss clamping with mix mode between 8.1.6 and 8.1.7
    author: wwei
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond818 = compareApplianceVersion(self.spsessions[0], "8.1.8")
        if self.beyond818:
            return
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        self.tgs = createAllTgInfos()
        self.tga = self.tgs[0]  # Traffic Generator A
        self.tgb = self.tgs[1]  # Traffic Generator B
        self.set_mss1 = "1000"
        self.set_mss2 = "800"
        self.set_default="9000"

    def before(self):
        self.orig_version = getApplianceVersion(self.spsessions[1],'full')
        logging.info('SPB version is: ' + self.orig_version)
        self.test_version = (lab_credentials.get('ip_0329') + '_67090')
        if "VXOA_BRANCH" in os.environ:
            self.final_version = os.environ["VXOA_BRANCH"]
            if self.final_version in self.orig_version:
                self.final_version = self.orig_version
        else:
            self.final_version = self.orig_version
        self.tb = GmsTestGlobals.getTestbed().name

        self.step.genInfo("Initializing...")
        if self.orig_version != self.test_version:
            self.step.genStep("Install SPB with version %s using upgrade script." % self.test_version)
            self.installAppliance(self.test_version)
            self.step.genStep("Verify SPB is installed correctly.")
        list(map(lambda x: x.close(), self.spsessions))
        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.step.genStep("Verify SPB is installed correctly.")
        test_version = '.'.join(re.split(r'\.|_', self.test_version)[:3])
        assert_equal(test_version, getApplianceVersion(self.spsessions[1], 'first_3d_str'))

    def installAppliance(self, version):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        i=1
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(self.spsessions[i], version, image_url)

    def test_tcpmss_mix_mode_between_816_and_817(self):
        if self.beyond818:
            return
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        self.before()
        self.spsessions[0].execute("system max-tcp-mss %s" % self.set_mss1)
        applianceCliToShell(self.spsessions[0])
        self.spsessions[0].execute("tcpdump -i bvi0 > /tmp/p1.pcap &")
        sendTrafficsOnPortsByTcpPerf(self.tgb, self.tga, [self.drive_data['port'][0]])
        time.sleep(60)
        abortSendTrafficsByTcpPerf(self.tgb, self.tga)
        time.sleep(3)
        output = self.spsessions[0].execute("cat /tmp/p1.pcap | grep mss")
        applianceShellToCli(self.spsessions[0])
        act_mss1 = re.findall(r'%s.*%s.*mss (\d+),' % (self.tgb['datapath_ip'], self.tga['datapath_ip']), output)[0]
        assert_equal(act_mss1, self.set_mss1)


    def tearDown(self):
        if self.beyond818:
            return
        if not self.beyond817:
            self.step.genInfo(
                "Appliance current version does not support TCP MSS test cases, expected 8.1.7 and higher version")
            return
        try:
            self.step.genStep("Restore changes.")
            self.step.genInfo('SPA current version is %s, SPB current version is %s,VXOA_BRANCH is %s' % (getApplianceVersion(self.spsessions[0],'first_3d_str'), getApplianceVersion(self.spsessions[1],'first_3d_str'), self.final_version))
            final_version = ('0.0.0.0') if os.environ['VXOA_BRANCH'] == 'trunk' else self.final_version
            if final_version.startswith(getApplianceVersion(self.spsessions[0],'first_3d_str')) == False or final_version.startswith(getApplianceVersion(self.spsessions[1],'first_3d_str')) == False:
                UpgradeAppliance.main(['', '-t', self.tb, '-b', self.final_version])
                self.step.genInfo("Wait for 10 seconds.")
                time.sleep(10)
            clearAllTgInfos(self.tgs)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
