import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_underlay,
    pytest.mark.underlay_tunnel_bandwidth_server,
    pytest.mark.TestVerifyTunnelBWServer
]
class TestVerifyTunnelBWServer(SystemVxoaUnderlayTunnelBandwidth, FlowsHelpers, TestCase):
    """
    VXOA-27658: Verify tunnel max BW Server mode
    author: ytan
    """
    def init(self):
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000], [1000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 3  # 3 minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[self.tb_para["SP1_APPIP"], self.tb_para["SP4_APPIP"]]]
        self.tunnel_mode = "udp"
        # TGs, server, client
        #self.tgs_name = ['autoul-tga1', 'autoul-tgb1']
        #self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.tgs = []
        self.wanemsessions = []

        #self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        #self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        #self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["", ""],
                     ["", ""]
                    ]

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_name = ['auto-vxa', 'auto-vxd']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)

        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = [None, None]
        self.wanemsessions = []
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000], [1000, 2000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 1  # minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[(lab_credentials.get('ip_0971')), (lab_credentials.get('ip_0964'))]]
        self.tunnel_mode = "udp"
        self.tunnel_names = []
        self.port = self.drive_data['port']
        configLocalSubnetsSharing(self.spsessions[0], status="enable", side='both')
        configLocalSubnetsSharing(self.spsessions[1], status="enable", side='both')
        self.spsessions[0].execute("system auto-syn enable")
        self.spsessions[1].execute("system auto-syn enable")
        self.init()

    def setBandwidth(self):
        mode = getSystemMode(self.spsessions[0])
        if "server" in mode:
            self.spsessions[0].execute("shaper inbound wan enable")
            self.spsessions[0].execute("shaper inbound wan traffic-class 1 excess-weight 100")
            self.spsessions[0].execute("system bandwidth wan0 max %d" % self.sys_max_bw)
            self.spsessions[0].execute("shaper outbound  wan max-bandwidth %d" % self.sys_max_bw)

            script = self.sps[0]['init_script']
            lines = script.splitlines()
            for line in lines:
                line = line.strip('\r')
                # system mode bridge bvi0 outbound-max-bw 4000
                if 'system mode' in line and 'outbound-max-bw' in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw_configurations[0][0])
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    self.spsessions[0].execute(' '.join(command_Array))

                if 'system mode' in line and 'inbound-max-bw' in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw_configurations[0][1])
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    self.spsessions[0].execute(' '.join(command_Array))
            self.spsessions[0].execute("wr m")

        mode = getSystemMode(self.spsessions[1])
        if "inline" in mode:
            self.spsessions[1].execute("shaper inbound wan enable")
            self.spsessions[1].execute("shaper inbound wan traffic-class 1 excess-weight 100")
            self.spsessions[1].execute("system bandwidth wan0 max %d" % self.sys_max_bw)
            self.spsessions[1].execute("shaper outbound  wan max-bandwidth %d" % self.sys_max_bw)

            script = self.spsessions[1].execute("show running-config")
            lines = script.splitlines()
            for line in lines:
                line = line.strip('\r')
                if 'system router' in line and 'outbound-max-bw' in line and "rtr2" in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw_configurations[1][0])
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    self.spsessions[1].execute(' '.join(command_Array))

                if 'system router' in line and 'inbound-max-bw' in line  and "rtr2" in line:
                    command_Array = line.split(' ')
                    command_Array[-1] = str(self.max_bw_configurations[1][1])
                    logging.info("Execute command: %s." % ' '.join(command_Array))
                    self.spsessions[1].execute(' '.join(command_Array))

            self.spsessions[1].execute("wr m")

    def verifyBandwidth(self):
        output = self.spsessions[0].execute("sh tunnel %s configured" % self.tunnel_names[0][0])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[1].strip())
        assert_true(display_bw == min(self.max_bw_configurations[0][0], self.max_bw_configurations[1][1], self.sys_max_bw))

        output = self.spsessions[1].execute("sh tunnel %s configured" % self.tunnel_names[1][0])
        configuration = re.findall(r'Max BW.*: (.*)', output)[0]
        display_bw = int(configuration.split("/")[1].strip())
        assert_true(display_bw == min(self.max_bw_configurations[0][1], self.max_bw_configurations[1][0], self.sys_max_bw))

    def test_VerifyTunnelBWServer(self):
        self.step.genStep("Test 1: Enable Inbound Shaper")
        self.disableDRC()
        self.enableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

        self.step.genStep("Test 2: Disable Inbound Shaper")
        self.disableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

    def before(self):
        pass


