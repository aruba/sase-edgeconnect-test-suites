import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.spirent_helpers import *
from testsuites.system.common.system_helpers import FlowsHelpers
from StcPython import StcPython

pytestmark = [
    pytest.mark.systemtest_vxoa_2k_tunnels,
    pytest.mark.group_2ktunnelflows
]
class TestSpirentTraffic2KTunnels(SystemVxoaSpirentNoTccTemp, TestCase):
    """
    VXOA-46001: Create 2k tunnels and send flow in each tunnel, verify flow could be sent correctly;
    Delete a few tunnels and re-create them, verify flow could be continuously sent without problem.

    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wesession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.fh = FlowsHelpers()
        self.stc = StcPython()
        self.frameMode = 'FIXED'
        self.frameSize = 64
        self.frameRate = 20
        self.numEntries = 2000
        self.numDeleted = 100
        self.gap = 0
        self.biDirectional = True
        self.txIpAddr = (lab_credentials.get('ip_0693'))
        self.rxIpAddr = (lab_credentials.get('ip_0718'))
        self.we_ips = self.getWanemIPs()
        self.dp_ips = self.getDpIPs()
        self.numHosts = self.numEntries + self.gap
        self.beyond9060 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0394')))
        self.create_label(type="wan", name="MPLS")
        self.create_label(type="wan", name="Internet")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[0],lable="MPLS",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="Internet", type="wan")
        self._add_Lan_WAN_label(interface="wan0",sp=self.sps[1],lable="MPLS",type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable="Internet", type="wan")

    def test_SpirentTraffic2KTunnels(self):
        self.collectInfo()
        self.confKvpeersOnWanem()
        self.deleteTunnels()
        self.add2kTunnels()
        self.createRoutePolicies()
        self.verifyTunnelsUpActive()

        self.spirentInit()
        self.send2kTraffic()
        self.verifyFlows()

        self.deleteAndRecreateTunnels()
        self.verifyTunnelsUpActive()
        self.verifyFlows()

    def tearDown(self):
        try:
            self.confKvpeersOnWanem(False)
            self.wesession.close()
            self.createRoutePolicies(False)
            self.deleteTunnels()
            self.abortTraffic()
            self.spirentClear()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep('****** Test Complete ******')

    def spirentInit(self):
        """
        Init config for Spirent
        :return:
        """
        self.step.genStep("Spirent init...")
        self.SpirentInit()
        SpirentFrameSizeAndRateChange(self.stc, self.sb_list[0], self.frameRate, self.frameSize)
        SpirentFrameSizeAndRateChange(self.stc, self.sb_list[1], self.frameRate, self.frameSize)

    def send2kTraffic(self):
        """
        Send 2000 traffic using Spirent
        :return:
        """
        self.step.genStep("Spirent run traffic.")
        self.SpirentRunTraffic()

    def spirentClear(self):
        """
        Clear config for Spirent
        :return:
        """
        self.step.genStep("****** Test Cleanup ******")

        # Release ports.
        self.step.genStep("Releasing ports ...")
        self.stc.release("{0}/{1}/{2} {3}/{4}/{5}".format(self.szChassisIp1, self.iTxSlot, self.iTxPort, self.szChassisIp2, self.iRxSlot, self.iRxPort))

        # Disconnect from a chassis
        self.step.genStep("Disconnect from the chassis ...")
        self.stc.disconnect(self.szChassisIp1)
        self.stc.disconnect(self.szChassisIp2)

        # Delete configuration
        self.step.genStep("Deleting project")
        self.stc.delete(self.hProject)

    def abortTraffic(self):
        """
        Stop Spirent traffic
        :return:
        """
        self.step.genInfo("Stop Spirent flows")
        self.stc.perform("GeneratorStop", GeneratorList='project1')
        for sess in self.spsessions:
            sess.execute("active-flows reset-all")

    def confKvpeersOnWanem(self, add=True):
        """
        Install or uninstall KVpeers on Wanem.
        :param add: True/False, install or uninstall
        :return:
        """
        self.step.genStep("Configure KVPeers on Wanem and add/del related routes.")
        cmds_add = ['insmod kvpeers.FC17.16k.ko',
                    ('ip route add ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1155')),
                    ('ip route add ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1156'))]
        cmds_rem = ['rmmod kvpeers',
                    ('ip route del ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1155')),
                    ('ip route del ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1156'))]

        cmds = cmds_add if add else cmds_rem
        for cmd in cmds:
            self.step.genInfo('Execute cmd: %s' % cmd)
            ret = self.wesession.execute(cmd)
            self.step.genInfo('Response: %s' % ret)

    def getWanemIPs(self):
        """
        Get virtual IPs of wanem used for tunnels creation
        :return:
        """
        ips = []
        for second in [192, 128]:
            sub_ips = []
            for i in range(8):
                for third in range(0, 250):
                    sub_ips.append("10.%s.%s.99" % (second+i, third))
            ips.append(sub_ips)
        return ips

    def getDpIPs(self):
        """
        Generate senders and receivers IPs.
        :return:
        """
        ips = []
        src_starter = self.txIpAddr
        dst_starter = self.rxIpAddr
        s1, s2, s3, s4 = src_starter.split(".")
        d1, d2, d3, d4 = dst_starter.split(".")
        for i in range(self.numEntries):
            ips.append(["%s.%s.%s.%s" % (s1, s2, s3, s4), "%s.%s.%s.%s" % (d1, d2, d3, d4)])
            if (int(s4) + 1) > 254:
                self.gap = self.gap + 2
                s4 = 1
                s3 = int(s3) +1
                d4 = 1
                d3 = int(d3) +1
            else:
                s4 = (int(s4) + 1)
                s3 = s3
                d4 = (int(d4) + 1)
                d3 = d3
        return ips

    def add2kTunnels_old(self):
        """
        Add 2000 IPSec tunnels.
        :return:
        """
        self.step.genStep("Add 2k tunnels.")
        for i,sp in enumerate(self.sps):
            src_ip = self.tb_para['SP%s_APPIP' % (i+1)]
            data = {}
            for num in range(self.numEntries):
                name = "%s_%s" % (sp['name'], num+1)
                data[name] = {'presharedkey': lab_credentials.get('ipsec_psk'),
                              'destination': self.we_ips[i][num],
                              'source': src_ip,
                              'admin': 'up',
                              'mode': 'ipsec'}
            appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data, sp)
            #self.recSysResources(self.spsessions)


    def add2kTunnels(self):
        """
        Add 2000 IPSec tunnels.
        :return:
        """
        self.step.genStep("Add 2k tunnels.")
        for i, sp in enumerate(self.sps):
            src_ip = self.tb_para['SP%s_APPIP' % (i + 1)]
            data = {}
            for num in range(self.numEntries):
                name = "%s_%s" % (sp['name'], num + 1)
                data[name] = {'presharedkey': lab_credentials.get('ipsec_psk'),
                              'destination': self.we_ips[i][num],
                              'source': src_ip,
                              'admin': 'up',
                              'mode': 'ipsec'}
            data1 = {}
            for num in range(self.numEntries):
                name = "%s_%s" % (sp['name'], num + 1)
                if sp['name'] == "imix-ecva":
                    remote = "imix-ecvb"
                else:
                    remote = "imix-ecva"
                data1[name] = {
                    "alias": name,
                    "mode": "transport",
                    "source": src_ip,
                    "local_vrf": 0,
                    "destination": self.we_ips[i][num],
                    "ipsec_suite_b": "none",
                    "admin": "up",
                    "pkt": {
                        "fec_enable_str": "disable",
                        "reorder_wait": 100,
                        "fec_reset_intvl": 10,
                        "fec_max_ratio": 10,
                        "fec_min_ratio": 0
                    },
                    "threshold": {
                        "retry_count": 30,
                        "fastfail": 0,
                        "latency": 0,
                        "loss": 0,
                        "jitter": 0,
                        "fastfail-wait-base": 150,
                        "fastfail-wait-rtt": 2
                    },
                    "ctrl_pkt": {
                        "dscp": "be"
                    },
                    "auto_mtu": True,
                    "mtu": "1500",
                    "max_bw_auto": True,
                    "min_bw": 100,
                    "udp_dest_port": 4163,
                    "udp_flows": 256,
                    "ipsec_enable": True,
                    "ipsec":
                        {
                            "security":
                                {
                                    "ah": {"algorithm": "sha1"},
                                    "esp": {"algorithm": ""}
                                },
                            "ipsec_suite_b": "none",
                            "lifetime": 360,
                            "lifebytes": 0,
                            "pfs": True,
                            "pfsgroup": "14",
                            "ike_aalg": "sha1",
                            "ike_ealg": "default",
                            "ike_version": 1,
                            "ike_prf": "auto",
                            "dhgroup": "14",
                            "ike_lifetime": 360,
                            "dpd_delay": 10,
                            "dpd_retry": 3,
                            "id_type": "ufqdn",
                            "id_str": "",
                            "exchange_mode": "main",
                            "ike_id_local": sp['name'],
                            "ike_id_remote": remote
                        },
                    "ipsec_arc_window": "8192",
                    "presharedkey": lab_credentials.get('ipsec_psk')
                }
            logger.info(self.beyond9060)
            if self.beyond9060:
                logger.info(data1)
                appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data1, sp)
            else:
                appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data, sp)


    def deleteTunnels(self):
        """
        Delete all tunnels.
        :return:
        """
        self.step.genStep("Delete all tunnels.")
        for sp in self.sps:
            tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, sp).keys()) if "default" not in x and "pass-through" not in x]
            self.step.genInfo("Delete %s tunnels." % len(tunnels))
            appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, tunnels, sp)
            #self.recSysResources(self.spsessions)
        self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def deleteAndRecreateTunnels(self, pick_num=None):
        """
        Delete and re-create tunnels as per the number in tunnel name.
        Since the route policies will be removed as the tunnels are deleted,
        we add the route policies again when tunnels are re-generated.
        :param pick_num: list type, the number in tunnel name
        :return:
        """
        pick_num = random.sample(list(range(1,self.numEntries+1)), self.numDeleted) if pick_num == None else pick_num
        tunnels = []
        for sp in self.sps:
            tunnels.append(applianceGetBySp(RestURL.TUNNELS, sp))
            t_names = ["%s_%s" % (sp['name'], x) for x in pick_num]
            self.step.genStep("Delete these tunnels and re-create them: %s" % t_names)
            appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, t_names, sp)

        self.step.genInfo("Sleep 180 seconds.")
        #time.sleep(180)

        # Sleep for 10 more mins otherwise HTTP Error 400: Bad Request seen wth POST while recreating tunnels
        self.step.genInfo("Sleep 600 more seconds.")
        time.sleep(800)
        self.step.genInfo("Sleeping done")
        self.step.genStep("Add 2k tunnels.")
        for i,sp in enumerate(self.sps):
            src_ip = self.tb_para['SP%s_APPIP' % (i+1)]
            data = {}
            for num in range(self.numEntries):
                name = "%s_%s" % (sp['name'], num+1)
                data[name] = {'presharedkey': lab_credentials.get('ipsec_psk'),
                              'destination': self.we_ips[i][num],
                              'source': src_ip,
                              'admin': 'up',
                              'mode': 'ipsec'}
            data1 = {}
            for num in range(self.numEntries):
                name = "%s_%s" % (sp['name'], num+1)
                if sp['name']=="imix-ecva":
                    remote="imix-ecvb"
                else:
                    remote="imix-ecva"
                data1[name] = {"admin": "up",
                               "alias": name,
                               "auto_mtu": True,
                               "ctrl_pkt": {
                                   "dscp": "be"
                               },
                               "gms_marked": False,
                               "gre_proto": 2048,
                               "id2": 0,
                               "ipsec_arc_window": "8192",
                               "ipsec_enable": True,
                               "presharedkey": lab_credentials.get('ipsec_psk'),
                               "ipsec_udp_sport": "",
                               "ipsec_udp_dport": "",
                               "ipsec": {
                                   "security": {
                                       "ah": {
                                           "algorithm": "sha1"
                                       },
                                       "esp": {
                                           "algorithm": ""
                                       }
                                   },
                                   "mode": "transport",
                                   "exchange_mode": "main",
                                   "ike_aalg": "sha1",
                                   "ike_ealg": "default",
                                   "dhgroup": "14",
                                   "pfs": True,
                                   "pfsgroup": "14",
                                   "id_type": 'ufqdn',
                                   "ike_version": 1,
                                   "esn": False,
                                   "id_str": "",
                                   "dpd_delay": 10,
                                   "dpd_retry": 3,
                                   "ike_lifetime": 360,
                                   "lifetime": 360,
                                   "lifebytes": 0,
                                   "ike_id_local": sp['name'],
                                   "ike_id_remote": remote
                               },
                               "max_bw": 200000,
                               "max_bw_auto": True,
                               "max_bw_unshaped": False,
                               "min_bw": 100,
                               "mode": "ipsec",
                               "mtu": 1500,
                               "peername": "",
                               "nat_mode": "none",
                               "pkt": {
                                   "coalesce_enable": True,
                                   "coalesce_wait": 0,
                                   "fec_enable_str": "disable",
                                   "fec_reset_intvl": 10,
                                   "fec_max_ratio": 10,
                                   "fec_min_ratio": 0,
                                   "frag_enable": True,
                                   "reorder_wait": 100
                               },
                               "tag_name": "",
                               "threshold": {
                                   "fastfail": 0,
                                   "fastfail-wait-base": 150,
                                   "fastfail-wait-rtt": 2,
                                   "jitter": 0,
                                   "latency": 0,
                                   "loss": 0,
                                   "retry_count": 30
                               },
                               "type": "static",
                               "udp_dest_port": 4163,
                               "udp_flows": 256,
                               "local_vrf": 0,
                               "source": src_ip,
                               "destination": self.we_ips[i][num]
                               }
            logger.info(self.beyond9060)
            if self.beyond9060:
                logger.info(data1)
                appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data1, sp)
            else:
                appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data, sp)
        self.createRoutePolicies()

    def verifyTunnelsUpActive(self):
        """
        Verify all tunnels are up and active.
        Check tunnels state every 30 seconds and print the up count.
        If not all tunnels are up in 10 loops, then delete the down ones
        and re-create them, re-do the state check again.
        :return:
        """
        self.step.genStep("Verify all tunnels are up and active.")
        tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, self.sps[0]).keys()) if
                   "default" not in x and "pass-through" not in x]

        for regen_loop in range(3):
            for i in range(20):
                # self.step.genInfo("Check tunnel state, round #%s." % (i+1))
                flag = True
                tunnels_state = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, self.sps[0])
                oper = [x['oper'] for x in list(tunnels_state.values())]
                up_count = oper.count("Up - Active") + oper.count("Up - Idle")
                self.step.genInfo("Tunnel up count: exp: %s, act: %s." % (self.numEntries, up_count))
                if up_count != self.numEntries:
                    flag = False
                if flag: break
                # self.recSysResources(self.spsessions)
                # self.step.genInfo("Sleep 30 seconds.")
                time.sleep(30)

            if flag: break
            # down_tunnels = [x for x in list(tunnels_state.items()) if x[1] not in ["Up - Active", "Up - Idle"]]
            down_tunnels = [x[0] for x in list(tunnels_state.items()) if x[1]['oper'] not in ["Up - Active", "Up - Idle"]]
            pick_num = [re.findall(r'_(\d+)', x)[0] for x in down_tunnels]
            self.deleteAndRecreateTunnels(pick_num)
        assert_true(flag)


    def createRoutePolicies(self, add=True):
        """
        Create 2000 route policies starting from rule 25010 or delete all route policies
        :param add: True/False, means add or delete
        :return:
        """
        self.step.genStep("%s 2k route policies." % ("Create" if add else "Delete"))
        ips = self.dp_ips
        data = {"data":
                     {"map1":
                          {"prio":
                               {"65535":{"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":False,"auto_ena":True,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":"","peer":"","auto_mod":"default","auto_prefif":"none"}},"match":{"0":{"acl":""}}}}}},
                "options":{"activeMap":"map1","selectedMap":"map1","merge":False,"templateApply":False}}
        for j in range(len(self.sps)):
            if add:
                for i in range(self.numEntries):
                    pri = "%s0" % (i+2501)
                    data['data']['map1']['prio'][pri] = {"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,"drop_ena":False,"auto_ena":False,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":"%s_%s" % (self.sps[j]['name'], (i+1)),"peer":"","auto_prefif":"none","auto_mod":"default"}},"match":{"0":{"src_ip":"%s/32" % (ips[i][0] if j == 0 else ips[i][1]),"dst_ip":"%s/32" % (ips[i][1] if j == 0 else ips[i][0])}}}
            appliancePostBySp(RestURL.ROUTE_MAPS, data, self.sps[j])
            #self.recSysResources(self.spsessions)
        self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

    def verifyFlows(self):
        self.step.genStep("Verify flows are using the correct tunnels.")

        for resent_loop in range(3):

            flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
            for i in range(self.numEntries):
                t_name = "%s_%s" % (self.sps[0]['name'], i + 1)
                # self.step.genInfo("Verify flow exists: %s, %s, %s, %s." % ("experimentation-and-testing", self.dp_ips[i][0], self.dp_ips[i][1], t_name))
                for j in range(10):
                    flag = True
                    specific_flow = [x for x in flows if x[3].lower() == "experimentation-and-testing"
                            and sorted(self.dp_ips[i]) == sorted([x[9], x[16]]) and x[27] == t_name and x[28] == t_name and x[29] == t_name]
                    if specific_flow:
                        break
                    else:
                        # self.recSysResources(self.spsessions)
                        # self.step.genInfo("No flow matches, sleep 10 seconds.")
                        time.sleep(10)
                        flows = applianceGetBySp(RestURL.FLOWS, self.sps[0])['flows']
                        flag = False

                if not flag:
                    # Specific flow doesn't match even after 10 round check, exit
                    self.step.genInfo("Verify flow exists: %s, %s, %s, %s." % (
                    "experimentation-and-testing", self.dp_ips[i][0], self.dp_ips[i][1], t_name))
                    self.step.genInfo("Specific flow doesn't match even after 10 round check.")
                    self.step.genInfo(flows)
                    break

            if flag: break #All flows match, exit

            self.step.genInfo("Sleep 10 second and re-send flows.")
            self.abortTraffic()
            time.sleep(10)
            self.send2kTraffic()

        assert_true(flag)

    def collectInfo(self):
        for i, sess in enumerate(self.spsessions):
            self.step.genStep("Collect info for appliance %s." % ("a" if i == 0 else "b"))
            sess.execute("show system capabilities")
            sess.execute("_spsexec free")