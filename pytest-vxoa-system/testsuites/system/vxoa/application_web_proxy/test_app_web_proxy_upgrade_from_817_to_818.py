import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper
import UpgradeAppliance


pytestmark = [
    pytest.mark.application_web_proxy,
    pytest.mark.test_app_web_proxy_upgrade_from_817_to_818,
    pytest.mark.skip()
]
class TestWebProxyUpgradeFrom817To818(SystemVxoaAppWebProxyTemp, TestCase):
    """
    VXOA-41522:ILRM,upgrade from <redacted-ip> => 8.1.8.X
    author: Roxanne
    """
    def init(self):
        self.tb = GmsTestGlobals.getTestbed().name
        self.final_version = '8.1.8'
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        # self.image = appliancehelper.getLatestImageVersion(self.final_version)
        self.image = self.getReleaseImageVersion(self.final_version)
        self.test_version = '8.1.7'
        self.web_app = self.drive_data['application'][2]

    def checkCurrentApplianceVersion(self):
        self.step.genStep("Check current appliance version")
        if self.orig_version != '8.1.7':
            self.step.genInfo('This test case only test 8.1.7')
            sys.exit(0)

    def __enableSubnetSharingAndAddLocal(self):
        self.step.genStep("Enable subnet sharing and add local subnets.")
        subents = {"auto_subnet": {"self": True, "add_local_lan": True, "add_local_wan": True}}
        self.indexes = ['a', 'b']
        list(map(lambda x: appliancePostByIndex(RestURL.SYSTEM, subents, x), self.indexes))

    def installAppliance(self, version, sp):
        self.image_url = "http://hq-img-srv/builds/releases/%s/image-%s.zip"
        image_url = self.image_url % (version, version)
        UpgradeAppliance.upgrade_func(sp, version, image_url)

    def __reboot_appliance(self):
        for i in range(2):
            self.spsessions[i].execute('wr m')
            self.spsessions[i].execute('reboot')
            session.waitForAppliancesToReboot([self.spsessions[i]])
            time.sleep(50)

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def getReleaseImageVersion(self, branch):
        url = "http://hq-img-srv/builds/releases/"
        resp = urllib.request.urlretrieve(url)
        with open(resp[0]) as f:
            content = f.readlines()

        patt = re.compile(self.__getVersionRegExString())
        matches = patt.findall(str(content))
        unique_matches = list(set(matches))
        unique_matches.sort()
        prefix = branch
        if (branch == "trunk"):
            prefix = ("0.0.0.0")

        patt = re.compile(prefix.replace(".", "\\."))
        matchedBuild = None
        for build in unique_matches:
            # find the last entry which matches the prefix
            # that is the latest build for that branch
            if (patt.match(build) is not None):
                # match - remember it
                matchedBuild = build

        if matchedBuild is not None:
            return re.findall(self.__getVersionRegExString(), matchedBuild)[0]
        else:
            raise Exception("Unable to find a matching build...")

    def installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.step.genInfo("Image '%s' will be installed." % self.image)
        for i, sess in enumerate(self.spsessions):
            self.step.genInfo(
                sess.execute("image upgrade http://hq-img-srv/builds/releases/%s/image-%s.zip" % (self.image, self.image)))
            self.step.genInfo("Wait for a few minutes.")
            result = session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=300, rebootTimeout=300)
            if not result:
                self.step.genInfo(
                    "Upgrade was failed for this reason: %s." % sess.execute("show image status"))
            assert_true(result)
            time.sleep(180)

    def after(self):
        cur_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        if cur_version != self.orig_version:
            self.step.genStep('Restore system on spa and spb.')
            for i in range(2):
                self.spsessions[i].execute("boot system next")
                self.spsessions[i].execute("wr m")
                self.spsessions[i].execute("reboot")
                session.waitForAppliancesToReboot([self.spsessions[i]])
                self.spsessions[i].close()
                time.sleep(30)
                self.spsessions[i] = ApplianceSession(self.sps[i])

    def test_app_web_proxy_upgrade_from_817_to_818(self):
        self.checkCurrentApplianceVersion()
        self.systemVxoaAppWebProxyTemp()
        self.installImage()
        self.sendTrafficThroughLocalProxyServer()
        self.verifyFlow(self.local_app, self.localproxyhost, self.localproxyport, self.sps[1], True, True)
        self.abortTraffic()

        self.sendTrafficThroughLocalProxyServer(False)
        self.web_app = self.drive_data['application'][1]
        self.verifyFlow(self.web_app, self.webproxyhost, self.webproxyport, self.sps[1], True, True)

        self.abortTraffic()

        self.checkProxyIPAddressTable()


