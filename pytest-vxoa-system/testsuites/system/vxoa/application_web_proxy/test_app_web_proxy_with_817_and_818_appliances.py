import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper
import UpgradeAppliance


pytestmark = [
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_with_817_and_818_appliances,
    pytest.mark.skip()
]
class TestWebProxyUpgradeFrom817To818(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41521:ILRM,check flows table in mix environment of <redacted-ip> and 8.1.8 appliances
    author: Roxanne
    """
    def init(self):
        self.web_app = self.drive_data['application'][2]

    def checkCurrentApplianceVersion(self):
        cur_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        if cur_version not in ('8.1.7', '8.1.8'):
            self.step.genInfo('This test case only test 8.1.7 or 8.1.8')
            sys.exit(0)

        will_install_version = ""
        if cur_version == "8.1.7":
            self.step.genInfo('Appliance spa is 8.1.7, will install 8.1.8 on appliance spb')
            will_install_version = '8.1.8'
        else:
            self.step.genInfo('Appliance spa is 8.1.8, will install appliance spb to 8.1.7')
            will_install_version = '8.1.7'

        spb_version = getApplianceVersion(self.spsessions[1], 'first_3d_str')
        if spb_version != will_install_version:
            latest_release_version = appliancehelper.getLatestImageVersion(will_install_version)
            self.installAppliance(latest_release_version, self.spsessions[1])

            self.__reboot_appliance()

            list(map(lambda x: x.close(), self.spsessions))
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            spb_version = getApplianceVersion(self.spsessions[1], 'first_3d_str')
            self.step.genInfo('Appliance spb version is %s' % spb_version)
            assert_true(spb_version == will_install_version)

            self.__enableSubnetSharingAndAddLocal()
            self.gmsrest.pushLabels()
            self.configLabelsOnSP()
            self.configRoute()

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def __reboot_appliance(self):
        self.spsessions[1].execute('wr m')
        self.spsessions[1].execute('reboot')
        session.waitForAppliancesToReboot([self.spsessions[1]])
        time.sleep(50)

    def installAppliance(self, version, sp):
        self.image_url = "http://hq-img-srv/builds/latest/%s/image-%s.img"
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(sp, version, image_url)

    def after(self):
        cur_version = getApplianceVersion(self.spsessions[1], 'first_3d_str')
        if cur_version in ('8.1.7', '8.1.8'):
            self.step.genStep('Restore system on spb.')
            self.spsessions[1].execute("boot system next")
            self.spsessions[1].execute("wr m")
            self.spsessions[1].execute("reboot")
            session.waitForAppliancesToReboot([self.spsessions[1]])
            self.spsessions[1].close()
            time.sleep(30)
            self.spsessions[1] = ApplianceSession(self.sps[1])

    def verifyFlow(self, exp_application, dst_ip, port, sp):
        details = self.getFlowDetailRest(self.tgb['datapath_ip'], dst_ip, port, exp_application, sp)
        if 'Web Proxy Detected' in details['General']['Stats']:
            act_detected = details['General']['Stats']['Web Proxy Detected']
            self.step.genInfo(
                "Verify flow details-Web Proxy Detected: Actual: %s, Expected: %s." % (act_detected, 'Yes'))
            assert_equal(act_detected, 'Yes')
        else:
            self.step.genInfo("Current version has no 'Web Proxy Detected' label ")

        if 'Priority in Map (ACL)' in details['General']['Route']:
            act_priority = details['General']['Route']['Priority in Map (ACL)']
        else:
            act_priority = details['General']['Route']['Priority in Map']
        self.step.genInfo(
            "Verify flow details-Priority in Map: Actual: %s, Expected: include 20000 or 200001." % act_priority)
        assert_true("20000" or "20001" in act_priority)

    def checkProxyIPAddressTable(self):
        self.step.genStep('Check proxy-ip-address table on appliance')
        cur_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        if cur_version == '8.1.8':
            response = self.spsessions[0].execute("show proxy-ip-addresses")
            assert_true(self.localproxyhost in response)
        else:
            response = self.spsessions[1].execute("show proxy-ip-addresses")
            assert_true(self.localproxyhost in response)
            assert_true(self.webproxyhost in response)

    def test_app_web_proxy_with_817_and_818_appliances(self):
        self.checkCurrentApplianceVersion()
        self.configPolicy()
        self.before()
        self.clearFlows()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[0])
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1])
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1])
        self.abortTraffic()
        self.checkProxyIPAddressTable()


