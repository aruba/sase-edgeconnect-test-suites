import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_interfaces,
    pytest.mark.historical_wan_interfaces_stats,
    pytest.mark.TestLan0BytesTXPingOptVXOA80To81,
    pytest.mark.skip()
]
class TestLan0BytesTXPingOptVXOA80To81(SystemVxoaHistoricalWanInterfacesStatsTemp, FlowsHelpers, TestCase):
    """
    VXOA-28292: Upgrade appliance from 8.0. to 8.1.5
    author: ytan
    """

    def init_sps(self):
        self.spa = "a"
        self.spb = "b"

    def init(self):
        if self.tb_para['testbed_type'] == 'hardware':
            self.tgs = createSpecificTgInfos(["autopfb-tga1", "autopfb-tgb1"], params_match_rule="full")
            self.interface_name = "tlan0"  # wan0, wan1, lan0, lan1 ...

        else:
            self.tgs = createSpecificTgInfos(["autoul-tga1", "autoul-tgb1"], params_match_rule="full")  # This name is from Components section
            self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        #self.tgs = createSpecificTgInfos(["autoul-tga1", "autoul-tgb1"], params_match_rule="full")  # This name is from Components section
        self.tunnel_mode = "udp"
        #self.interface_name = "lan0"  # wan0, wan1, lan0, lan1 ...
        self.protocol_type = "ping"  # ping, tcp, udp
        # optimized, pass-through, pass-through-unshaped
        self.traffic_type = "optimized"
        # bytes_tx,bytes_rx,pkts_tx,pkts_rx,ohead_bytes_tx,ohead_bytes_rx,ohead_pkts_tx,ohead_pkts_rx,fwdrops_bytes_tx,fwdrops_bytes_rx,fwdrops_pkts_tx,fwdrops_pkts_rx
        self.verify_field = "bytes_tx"
        self.sys_max_bw = 4000
        self.orig_version = ApMgmGlobals.getApVer()
        self.tb = GmsTestGlobals.getTestbed().name

    def __getCurrentVersion(self, spsession):
        """
        Get current appliance version.
        """
        response = spsession.execute("show version")
        version = re.findall(r'ECOS ([0-9\._]+)', response)[0]
        self.step.genInfo("Current version: %s." % version)
        return version

    def before(self):
        self.prev_version = (lab_credentials.get('ip_0286') + "_69932")
        self.next_version =  os.environ['VXOA_BRANCH']
        if not self.__getCurrentVersion(self.spsessions[0]).startswith(self.prev_version):
            for i in [0,1]:
                self.upgradeImage(self.prev_version, 'http://hq-img-srv/builds/releases/{0}/image-{0}.zip'.format(self.prev_version))

            map(lambda x: x.close(), self.spsessions)
            self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))

        self.step.genStep("Upgrade the appliances to version %s" % self.next_version)
        self.image = appliancehelper.getLatestImageVersion(self.next_version)

        location = "http://hq-img-srv/builds/latest/image-%s.img" % self.image
        self.__update_image_cli(location)

        self.__reboot_appliance()

        map(lambda x: x.close(), self.spsessions)
        self.spsessions = list(map(lambda x: ApplianceSession(x), self.sps))
        self.spsessions_shell = ApplianceSession(self.sps[0])  # this is for shell command

    def __update_image_cli(self, location):
        retVal = 0
        # image boot next
        self.spsessions[0].execute('boot system next')
        self.spsessions[1].execute('boot system next')
        time.sleep(5)

        cliCmd = 'image install {}'.format(location)
        cliRet = self.spsessions[0].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        cliRet = self.spsessions[1].execute(cliCmd)
        # check if the image "in progress"
        if "in progress" in cliRet:
            self.step.genStep('Download and Install in progress')

        self.step.genStep('Wait 15 seconds to check if download is happening')
        time.sleep(5)
        # Fixme, test should stop if no Download is detected as if image name is wrong
        cnt = 0
        while cnt < 20:
            cliRet = self.spsessions[0].execute('show image status')
            cnt += 1
            if '100%' in cliRet:
                if cnt > 0:
                    self.step.genStep('Download done')
                    retVal += 1
                break
            else:
                self.step.genStep('Download status check attempt {0}'.format(cnt))
            time.sleep(10)
        time.sleep(20)

        return retVal

    def __reboot_appliance(self):
        for spsess in self.spsessions:
            spsess.execute('wr m')
            spsess.execute('reboot')
        session.waitForAppliancesToReboot(self.spsessions)
        time.sleep(20)

    def tearDown_Case(self):
        self.step.genStep('Restore all appliances to the original version.')
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])

    def test_Lan0BytesTXPingOptVXOA80To81(self):
        self.systemVxoaHistoricalWanInterfacesStatsTemp()


