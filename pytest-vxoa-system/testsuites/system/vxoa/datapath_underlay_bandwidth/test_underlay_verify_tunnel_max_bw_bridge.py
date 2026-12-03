import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_underlay,
    pytest.mark.underlay_tunnel_bandwidth_bridge,
    pytest.mark.TestVerifyTunnelBWBridge
]
class TestVerifyTunnelBWBridge(SystemVxoaUnderlayTunnelBandwidth, FlowsHelpers, TestCase):
    """
    VXOA-27646: Verify tunnel max BW Bridge mode
    author: ytan
    """
    def init(self):
        self.traffic_verify = {"tx": self.spsessions[1], "rx": self.spsessions[0]}
        self.sys_max_bw = 4000
        self.max_bw = 1  # unit: Mbits
        self.max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 3  # 3 minutes
        self.deviation = 0.2
        self.tunnel_ip_pairs = [[self.tb_para["SP1_APPIP"], self.tb_para["SP2_APPIP"]], [self.tb_para["SP3_APPIP"], self.tb_para["SP4_APPIP"]]]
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
        self.sp_name = ['auto1-vx1000a', 'auto1-vx1000b']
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
        self.max_bw_configurations = [[5000, 6000, 7000, 8000], [1000, 2000, 3000, 4000]]  # [sp1_1st out bw, sp1_1st in bw, sp1_2nd out bw, sp1_2nd in bw],[ sp2_1st ...
        self.duration = 1  # minutes
        self.deviation = 0.2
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
        for i, spsession in enumerate(self.spsessions):
            if "bridge" in mode:
                spsession.execute("shaper inbound wan enable")
                spsession.execute("shaper inbound wan traffic-class 1 excess-weight 100")
                spsession.execute("system bandwidth wan0 max %d" % self.sys_max_bw)
                spsession.execute("shaper outbound  wan max-bandwidth %d" % self.sys_max_bw)

                script = self.sps[i]['init_script']
                lines = script.splitlines()
                for line in lines:
                    line = line.strip('\r')
                    # system mode bridge bvi0 outbound-max-bw 4000
                    if 'system mode' in line and 'outbound-max-bw' in line and "bvi0" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][0])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system mode' in line and 'inbound-max-bw' in line and "bvi0" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][1])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system mode' in line and 'outbound-max-bw' in line and "bvi1" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][2])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))

                    if 'system mode' in line and 'inbound-max-bw' in line and "bvi14" in line:
                        command_Array = line.split(' ')
                        command_Array[-1] = str(self.max_bw_configurations[i][3])
                        logging.info("Execute command: %s." % ' '.join(command_Array))
                        spsession.execute(' '.join(command_Array))
            elif "inline" in mode:
                pass

            spsession.execute("wr m")

    def test_VerifyTunnelBWBridge(self):
        self.step.genStep("Test 1: Enable Inbound Shaper")
        self.disableDRC()
        self.enableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

        self.step.genStep("Test 2: Disable Inbound Shaper")
        self.disableShaper()
        self.systemVxoaUnderlayTunnelBandwidth()

    def before(self):
        pass

    def tearDown_Case(self):
        for i, spsession in enumerate(self.spsessions):
            cmds = [x for x in self.sps[i]['init_script'].split('\r\n') if 'system mode' in x]
            list(map(lambda x: spsession.execute('no system router rtr%s' % x), list(range(1, 5))))
            list(map(lambda x: spsession.execute(x), cmds))
            spsession.execute('write memory')
        time.sleep(60)

