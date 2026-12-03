import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_upgrade_appliance_from_without_to_with_nat,
    pytest.mark.skip()
]
class TestUpgradeApplianceFromWithoutToWithNat(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53408: Upgrade the appliance from build without to with NAT and see NAT tab is displayed
    author: Roxanne
    """
    def init(self):
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.test_version = '8.1.9'
        self.final_version = '8.2.1'

        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_upgrade_appliance_from_without_to_with_nat(self):
        self.systemVxoaBranchNatTemp()

    def before(self):
        if self.orig_version != self.test_version:
            self.step.genInfo('This test case only test %s upgrade to %s' % (self.test_version, self.final_version))
            sys.exit(0)
        else:
            self.installImage()
            self.spsessions = [ApplianceSession(x) for x in self.sps]

    def installImage(self):
        """
        Upgrade appliance with specific image version using CLI.
        """
        self.image = self.getReleaseImageVersion(self.final_version)
        self.step.genInfo("Image '%s' will be installed." % self.image)
        for i, sess in enumerate(self.spsessions):
            self.step.genInfo(
                sess.execute("image upgrade http://hq-img-srv/builds/releases/%s/image-%s.zip" % (self.image, self.image)))
            self.step.genInfo("Wait for a few minutes.")
            result = session.waitForAppliancesToReboot([self.spsessions[i]], unreachableTimeout=600, rebootTimeout=600)
            if not result:
                self.step.genInfo(
                    "Upgrade was failed for this reason: %s." % sess.execute("show image status"))
            assert_true(result)
            time.sleep(180)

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

    def __getVersionRegExString(self):
        return "\d+\.\d+\.\d+\.\d+_\d+[p]?"

    def tearDown(self):
        try:
            self.step.genStep("Restore settings")
            self.after()
            self.abortTraffic()
            deleteTunnel(self.spsessions)
            self.restoreStaticRoute()
            self.deleteNatRules()
            clearAllTgInfos(self.tgs)
            self.current = getApplianceVersion(self.spsessions[0], 'first_3d_str')
            if self.current != self.orig_version:
                list(map(lambda x: x.execute('boot system next'), self.spsessions))
                list(map(lambda x: x.execute('wr m'), self.spsessions))
                list(map(lambda x: x.execute('reboot'), self.spsessions))
                session.waitForAppliancesToReboot([self.spsessions[0]])
                session.waitForAppliancesToReboot([self.spsessions[1]])
                time.sleep(50)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
