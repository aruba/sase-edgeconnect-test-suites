import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_2k_tunnels,
    pytest.mark.test_2ka_port_scan_verify_in_2Ktunnels
]
class TestPortScan2KTunnels(SystemVxoaTemp, SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46647:Test on 2K tunnel test bed
    author:zdai
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.wesession = createWanemCliSession()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs_info = createSpecificTgInfos(['tga', 'tgb'])
        self.tga = self.tgs_info[0]  # Traffic Client A
        self.tgb = self.tgs_info[1]  # Traffic Server B
        self.spsession_shell = ApplianceSession(self.sps[0])
        applianceCliToShell(self.spsession_shell)
        self.numEntries = 2000
        self.gap = 0
        self.txIpAddr = (lab_credentials.get('ip_0693'))
        self.rxIpAddr = (lab_credentials.get('ip_0718'))
        self.we_ips = self.getWanemIPs()
        self.dp_ips = self.getDpIPs()
        self.beyond9060 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0394')))
        self.create_label(type="wan", name="MPLS")
        self.create_label(type="wan", name="Internet")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="Internet", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[1], lable="Internet", type="wan")

    def systemVxoaPortScanTemp(self):
        self.confKvpeersOnWanem()
        self.deleteTunnels()
        self.add2kTunnels()
        self.verifyTunnelsUpActive()
        self.createRoutePolicies()
        self.clearFlows()
        self.step.genInfo("Get state first")
        enque_ori = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        # self.step.genInfo(enque_ori)
        self.sendNmapTraffic()
        enque_ori1 = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.sendNmapTraffic()
        time.sleep(3)
        self.step.genInfo("Get state second")
        enque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        # self.step.genInfo(enque_cur)

        assert_true(sum(enque_ori) < sum(enque_cur))
        assert_true(sum(enque_ori1) < sum(enque_cur))
        self.sendNmapTraffic()
        self.sendNmapTraffic()
        time.sleep(3)
        high_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="high")
        assert_equal(0, high_fullque_cur[0])
        low_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="low")
        assert_false(sum(low_fullque_cur) == 0)

    def test_2ka_port_scan_verify_in_2Ktunnels(self):
        self.systemVxoaPortScanTemp()

    def tearDown(self):
        try:
            self.confKvpeersOnWanem(False)
            self.wesession.close()
            self.deleteTunnels()
            self.createRoutePolicies(False)
            self.abortSendTraffics()

        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def sendNmapTraffic(self):
        self.step.genStep("Send flows from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 10m %s &' % self.tb_para['TG2_DPIP'],
                                   timeout=2)
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def confKvpeersOnWanem(self, add=True):
        """
        Install or uninstall KVpeers on Wanem.
        :param add: True/False, install or uninstall
        :return:
        """
        self.step.genStep("Configure KVPeers on Wanem and add/del related routes.")

        """
        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        cmds_add = ['mkdir /tools', 'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
                    'cp /tools/lib/kvpeers.FC%s.16k.ko /root' % version, 'cd /root','insmod kvpeers.FC%s.16k.ko' % version,
                    'ip route add <redacted-ip>/10 via <redacted-ip>',
                    'ip route add <redacted-ip>/10 via <redacted-ip>']
        cmds_rem = ['rmmod kvpeers',
                    'ip route del <redacted-ip>/10 via <redacted-ip>',
                    'ip route del <redacted-ip>/10 via <redacted-ip>',
                    'umount /tools','rm -rf /root/kvpeers.FC%s.16k.ko' % version]
        """

        cmds_add = ['insmod kvpeers.FC17.16k.ko',
                    ('ip route add ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1155')),
                    ('ip route add ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1156'))]
        cmds_rem = ['rmmod kvpeers',
                    ('ip route del ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1155')),
                    ('ip route del ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1156'))]

        cmds = cmds_add if add else cmds_rem
        for cmd in cmds:
            # self.step.genInfo('Execute cmd: %s' % cmd)
            ret = self.wesession.execute(cmd)
            # self.step.genInfo('Response: %s' % ret)

    def add2kTunnels_old(self):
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
            # self.step.genInfo(data)
            appliancePostBySp(RestURL.ADDMULTIPLETUNNELS, data, sp)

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
                              {"65535": {"comment": "", "set": {
                                  "0": {"down_action": "pass-through", "auto_overlay": 0, "drop_ena": False,
                                        "auto_ena": True, "passthru_ena": False, "passthru_shape_ena": True,
                                        "tun_pri": "", "peer": "", "auto_mod": "default", "auto_prefif": "none"}},
                                         "match": {"0": {"acl": ""}}}}}},
                "options": {"activeMap": "map1", "selectedMap": "map1", "merge": False, "templateApply": False}}
        for j in range(len(self.sps)):
            if add:
                for i in range(self.numEntries):
                    pri = "%s0" % (i + 2501)
                    data['data']['map1']['prio'][pri] = {"comment": "",
                                                         "set": {"0": {"down_action": "pass-through", "auto_overlay": 0,
                                                                       "drop_ena": False, "auto_ena": False,
                                                                       "passthru_ena": False,
                                                                       "passthru_shape_ena": True,
                                                                       "tun_pri": "%s_%s" % (
                                                                       self.sps[j]['name'], (i + 1)), "peer": "",
                                                                       "auto_prefif": "none", "auto_mod": "default"}},
                                                         "match": {"0": {
                                                             "src_ip": "%s/32" % (ips[i][0] if j == 0 else ips[i][1]),
                                                             "dst_ip": "%s/32" % (ips[i][1] if j == 0 else ips[i][0])}}}
            appliancePostBySp(RestURL.ROUTE_MAPS, data, self.sps[j])
            # self.recSysResources(self.spsessions)
        # self.step.genInfo("Sleep 30 seconds.")
        time.sleep(30)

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

    def deleteAndRecreateTunnels(self, pick_num=None):
        """
        Delete and re-create tunnels as per the number in tunnel name.
        Since the route policies will be removed as the tunnels are deleted,
        we add the route policies again when tunnels are re-generated.
        :param pick_num: list type, the number in tunnel name
        :return:
        """
        pick_num = random.sample(list(range(1, self.numEntries + 1)), self.numDeleted) if pick_num == None else pick_num
        self.step.genInfo("Tunnels picked for deletion: {} ".format(pick_num))
        tunnels = []
        for sp in self.sps:
            tunnels.append(applianceGetBySp(RestURL.TUNNELS, sp))
            t_names = ["%s_%s" % (sp['name'], x) for x in pick_num]
            # self.step.genStep("Delete these tunnels and re-create them: %s" % t_names)
            self.step.genInfo("Tunnel names for deletion: {}".format(t_names))
            appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, t_names, sp)

        # self.step.genInfo("Sleep 600 seconds.")
        time.sleep(800)

        self.step.genStep("Add deleted tunnels.")
        for i, sp in enumerate(self.sps):
            src_ip = self.tb_para['SP%s_APPIP' % (i + 1)]
            data = {}
            for num in pick_num:
                name = "%s_%s" % (sp['name'], num)
                data[name] = {'presharedkey': lab_credentials.get('ipsec_psk'),
                              'destination': self.we_ips[i][num],
                              'source': src_ip,
                              'admin': 'up',
                              'mode': 'ipsec'}
            data1 = {}
            for num in pick_num:
                name = "%s_%s" % (sp['name'], num)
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
            # self.recSysResources(self.spsessions)
        # self.createRoutePolicies()

    def deleteTunnels(self):
        """
        Delete all tunnels.
        :return:
        """
        self.step.genStep("Delete all tunnels.")
        for sp in self.sps:
            tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, sp).keys()) if
                       "default" not in x and "pass-through" not in x]
            # self.step.genInfo("Delete %s tunnels." % len(tunnels))
            appliancePostBySp(RestURL.DELETEMULTIPLETUNNELS, tunnels, sp)
            # self.recSysResources(self.spsessions)
        # self.step.genInfo("Sleep 10 seconds.")
        time.sleep(10)

    def abortSendTraffics(self):
        self.tga['tgsess'].execute("killall iperf3")
        self.tga['tgsess'].execute("killall iperf")
        self.tga['tgsess'].execute("killall ping")
        self.tga['tgsess'].execute("killall nmap")
        self.tgb['tgsess'].execute("killall iperf3")
        self.tgb['tgsess'].execute("killall iperf")
        self.tgb['tgsess'].execute("killall ping")
        self.tgb['tgsess'].execute("killall nmap")
        self.clearFlows()