import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_port_scan,
    pytest.mark.datapath_portscan,
    pytest.mark.test_port_scan_verify_100tunnels_nmap
]
class TestPortScan2KTunnels(SystemVxoaPortScanTemp, TestCase):
    """
    VXOA-46648: Test with 100 tunnel and scanning 100 targets using nmap
    author:zdai
    """

    def init(self):
        self.overlay_name = "tktunnels"
        self.numEntries = 100
        self.beyond9060 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0394')))

    def systemVxoaPortScanTemp(self):
        self.confKvpeersOnWanem(self.wanemsessions[0])
        self.deleteTunnels()
        self.add2kTunnels()
        self.createRoutePolicies()
        self.verifyTunnelsUpActive()
        self.abortSendTraffics()
        enque_ori = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.sendNmapTraffic()
        enque_ori1 = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        self.sendNmapTraffic()
        time.sleep(3)
        enque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Enqueue-lowque", veriqueue="low")
        assert_true(sum(enque_ori) < sum(enque_ori1))
        assert_true(sum(enque_ori1) < sum(enque_cur))

        self.sendNmapTraffic()
        self.sendNmapTraffic()
        time.sleep(3)
        high_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="high")
        assert_equal(0, high_fullque_cur[0])
        low_fullque_cur = self.get_queue(spsession=self.spsessions[0], vericolumn="Full-lowque", veriqueue="low")
        assert_false(sum(low_fullque_cur) == 0)

    def compare_sumary(self,arrayname,arrayname1):
        flag = False
        sum1 = 0
        sum_ary = []
        for i,info in [arrayname,arrayname1]:
            for j in info:
                sum1 = sum1+int(j)
            sum_ary.append(sum1)
        if(sum_ary[0]>sum_ary[1]):
            flag=True
            return flag
        else:
            return flag

    def sendNmapTraffic(self):
        self.clearFlows()
        self.verifyFlowEmpty()
        self.step.genStep("Send flows from tga to tgb.")
        self.tga['tgsess'].execute('nohup nmap -p 1-65535 -T4 -A -v --host-timeout 20m %s &' % self.tb_para['TG2_DPIP'])
        self.step.genStep("Send traffic to %s already" % self.tb_para['TG2_DPIP'])

    def test_port_scan_verify_100tunnels_nmap(self):
        self.systemVxoaPortScanTemp()



    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.confKvpeersOnWanem(self.wanemsessions[0], add=False)
            self.deleteTunnels()
            closeWanemCliSession(self.wanemsessions[0])
            closeWanemCliSession(self.wanemsessions[1])
            self.abortSendTraffics()
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def confKvpeersOnWanem(self, wanemsession, add=True):
        """
        Install or uninstall KVpeers on Wanem.
        :param add: True/False, install or uninstall
        :return:
        """
        self.step.genStep("Configure KVPeers on Wanem and add/del related routes.")
        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        cmds_add = ['mkdir /tools',
                    'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
                    'cp /tools/lib/kvpeers.FC%s.16k.ko /root' % version, 'cd /root',
                    'insmod kvpeers.FC%s.16k.ko' % version,
                    ('ip route add ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1325')),
                    ('ip route add ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1330'))]
        cmds_rem = ['rmmod kvpeers',
                    ('ip route del ' + lab_credentials.get('ip_2301') + '/10 via ' + lab_credentials.get('ip_1325')),
                    ('ip route del ' + lab_credentials.get('ip_2358') + '/10 via ' + lab_credentials.get('ip_1330')),
                    'umount /tools', 'rm -rf /root/kvpeers.FC%s.16k.ko' % version]

        cmds = cmds_add if add else cmds_rem
        for cmd in cmds:
            self.step.genInfo('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            self.step.genInfo('Response: %s' % ret)

    def add2kTunnels(self):
        """
        Add 2000 IPSec tunnels.
        :return:
        """
        self.step.genStep("Add 2k tunnels.")
        for i,sp in enumerate(self.sps):
            if i==1:
                out_nat=0
            else:
                out_nat=1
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
                if sp['name']=="OFFSHORE8-ECVA":
                    remote="OFFSHORE8-ECVB"
                else:
                    remote="OFFSHORE8-ECVA"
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
                                   "id_type": 'address',
                                   "ike_version": 1,
                                   "esn": False,
                                   "id_str": "",
                                   "dpd_delay": 10,
                                   "dpd_retry": 3,
                                   "ike_lifetime": 360,
                                   "lifetime": 360,
                                   "lifebytes": 0,
                                   "ike_id_local": self.we_ips[out_nat][num],
                                   "ike_id_remote": ""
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
                    data['data']['map1']['prio'][pri] = {"comment":"","set":{"0":{"down_action":"pass-through","auto_overlay":0,
                                                                                  "drop_ena":False,"auto_ena":False,"passthru_ena":False,"passthru_shape_ena":True,"tun_pri":"%s_%s" % (self.sps[j]['name'], (i+1)),"peer":"","auto_prefif":"none","auto_mod":"default"}},"match":{"0":{"src_ip":"%s/32" % (ips[i][0] if j == 0 else ips[i][1]),"dst_ip":"%s/32" % (ips[i][1] if j == 0 else ips[i][0])}}}
            appliancePostBySp(RestURL.ROUTE_MAPS, data, self.sps[j])
            #self.recSysResources(self.spsessions)
        self.step.genInfo("Sleep 30 seconds.")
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
        tunnels = [x for x in list(applianceGetBySp(RestURL.TUNNELS, self.sps[0]).keys()) if "default" not in x and "pass-through" not in x]

        for regen_loop in range(3):
            for i in range(10):
                self.step.genInfo("Check tunnel state, round #%s." % (i+1))
                flag = True
                tunnels_state = appliancePostBySp(RestURL.GETSTATEMULTIPLETUNNELS, tunnels, self.sps[0])
                oper = [x['oper'] for x in list(tunnels_state.values())]
                up_count = oper.count("Up - Active") + oper.count("Up - Idle")
                self.step.genInfo("Tunnel up count: exp: %s, act: %s." % (self.numEntries, up_count))
                if up_count != self.numEntries:
                    flag = False
                if flag: break
                #self.recSysResources(self.spsessions)
                self.step.genInfo("Sleep 30 seconds.")
                time.sleep(30)

            if flag: break
            down_tunnels = [x for x in list(tunnels_state.items()) if x[1] not in ["Up - Active", "Up - Idle"]]
            pick_num = [re.findall(r'_(\d+)', x[0])[0] for x in down_tunnels]
            #self.deleteAndRecreateTunnels(pick_num)

        assert_true(flag)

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
