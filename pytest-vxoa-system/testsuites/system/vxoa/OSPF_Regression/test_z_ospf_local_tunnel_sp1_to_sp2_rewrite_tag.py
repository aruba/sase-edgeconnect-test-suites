import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from api.cli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.test_z_ospf_local_tunnel_sp1_to_sp2_rewrite_tag,
    pytest.mark.systest_vxoa_ospf_regression_on_RegTestBed,
    pytest.mark.ospf_common
]

class test_z_ospf_local_tunnel_sp1_to_sp2_rewrite_tag(TunnelsCli,TestCase):
    """
    VXOA-50306: Automation task for VXOA-47735 and VXOA-48089 OSPF tag update
    author: zdai
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.gmsrest = GmsRest()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.acl_name = "acl_test"
        # ECV
        self.sp_name = ['ECVA','ECVB']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        
        self.vra1_g1 = self.tb_params['VR1-g1']
        self.vra1_g2 = self.tb_params['VR1-g2']

        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.sp1routerid=self.lan0+'.100'
 
        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']

        self.sp2lan0, self.sp2lan0_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2routerid=self.sp2lan0+'.100'
        
        self.vrc2_g1 = self.tb_params['VR3-g1']
        self.vrc2_g2 = self.tb_params['VR3-g2']
        self.vrc2_g3 = self.tb_params['VR3-g3']
        self.tga1_eth1 = self.tb_params['ospfreg-tga1']
        self.tga2_eth1 = self.tb_params['ospfreg-tga2']

        # VR1        
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        IpAddr1 = vrs[0]['mgmt_addr']
        UserName1 = vrs[0]['login']
        PassWord1 = vrs[0]['password']
        Port1 = 23
        self.step.genInfo( " The VR1 telnet ip: %s " % IpAddr1)
        self.cVR1 = TelnetTools(IpAddr1, UserName1, PassWord1, Port1)
        self.VR1 = OSPF_VR_lib()
        self.VR1num = self.VR1.getVRNum(vrs[0]['name'])
        self.cVR1.TelnetOpen()
        self.cVR1.TelnetCommand('terminal length 0')
        self.VR1RouterId = '100.1.1.'+self.VR1num

        # VR3
        count=len(vrs)
        for x in range(int(count)):
            if vrs[x]['name'] == 'VR3':            
                IpAddrVRC1 = vrs[x]['mgmt_addr']
                UserNameVRC1 = vrs[x]['login']
                PassWordVRC1 = vrs[x]['password']
        Port2 = 23
        self.step.genInfo(" The VRC1/VR3 telnet ip : %s" % IpAddrVRC1 )
        self.cVR3 = TelnetTools(IpAddrVRC1, UserNameVRC1, PassWordVRC1, Port2)
        self.VR3 = OSPF_VR_lib()
        self.VR3num = self.VR3.getVRNum(vrs[2]['name'])
        self.cVR3.TelnetOpen()
        self.cVR3.TelnetCommand('terminal length 0')
        self.VR3RouterId = '100.1.3.'+self.VR3num

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version817 = self.vxoa_version.startswith("8.1.7")
        # self.byond817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        label = applianceGetBySp(RestURL.INTERFACES_LABELS,self.sps[0])
        if "MPLS" == label['wan']['1']:
            self.label_mpls = self.drive_data['wan_labels_817'][0]
            self.label_inet = self.drive_data['wan_labels_817'][1]
        else:
            self.label_mpls = self.drive_data['wan_labels'][0]
            self.label_inet = self.drive_data['wan_labels'][1]

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = self.vxoa_version.startswith('8.2.1')

    def test_z_ospf_local_tunnel_sp1_to_sp2_rewrite_tag(self):
        self.configOverlay()
        self.step.genStep("Config appliance redistribute lan and wan interface.")
        self.cmds=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable']
        list(map(lambda x: self.spsessions[0].execute(x), self.cmds))
        list(map(lambda x: self.spsessions[1].execute(x), self.cmds))

        self.step.genStep("Configure OSPF between VR1 and SP1.")
        self.sp1lan0, self.sp1lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.step.genInfo(" In VR1, config ospf area 0.")
        vrcmd = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.VR1RouterId,
                 ('network %s 0.0.0.255 area 0') % self.sp1lan0_zero, 'redistribute connected tag 30', 'exit', 'exit']
        for x in vrcmd:
            self.cVR1.TelnetCommand(x)
        self.step.genInfo(" In SP1, config ospf area 0. ")
        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp1routerid, 'ospf interface lan0',
                      'ospf enable', 'system auto-subnet ospf-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Configure OSPF between VR3 and SP2.")
        self.sp2lan0, self.sp2lan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.step.genInfo(" In VR3, config ospf area 0.")
        vrcmd = ['config t', 'no router ospf 1', 'router ospf 1', 'router-id %s' % self.VR3RouterId,
                 ('network %s 0.0.0.255 area 0') % self.sp2lan0_zero, 'exit', 'exit']
        for x in vrcmd:
            self.cVR3.TelnetCommand(x)

        self.step.genInfo(" In SP2, config ospf area 0. ")
        if self.version821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])

        self.ospfc = ['bgp disable', 'ospf disable', 'ospf router-id %s' % self.sp2routerid, 'ospf interface lan0',
                      'ospf enable', 'system auto-subnet ospf-redistribute enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genInfo("Verify SP1, VR1 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.VR1RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.VR1RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.VR1RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genInfo("Verify SP2, VR3 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.VR3RouterId)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.VR3RouterId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.VR3RouterId)
            assert_equal(self.isup, 'yes')

        self.step.genStep(("VR1 redistribute " + lab_credentials.get('ip_3104') + "/24 connected route with tag 30 to SP1"))
        vr1cmd = ['config t', 'interface loop 12', ('ip add ' + lab_credentials.get('ip_3105') + ' 255.255.255.0'), 'exit', 'exit']
        list(map(lambda x: self.cVR1.TelnetCommand(x), vr1cmd))
        self.step.genStep((" Verify SP1 has " + lab_credentials.get('ip_3104') + "/24 with tag 30."))
        currentVersion = self.sp1.getCurrentVersion(self.spsessions[0])
        flag = cal = 0
        sp1res = self.spsessions[0].execute("internal query get - /cn/tunneld/subnet/state/all")
        while (lab_credentials.get('ip_3104') + "/24") not in sp1res:
            time.sleep(10)
            sp1res = self.spsessions[0].execute("internal query get - /cn/tunneld/subnet/state/all")
            cal += 1
            if cal == 5 or (lab_credentials.get('ip_3104') + "/24") in sp1res:
                assert_true((lab_credentials.get('ip_3104') + "/24") in sp1res)
                break
        for x in range(10):
            for x, info in enumerate(sp1res.splitlines()):
                if x < 2 or x == len(sp1res.splitlines())-1:
                    pass
                else:
                    bb1 = info.split('|')
                    if bb1[2] == (lab_credentials.get('ip_3104') + "/24"):
                        self.step.genInfo("currentVersion:%s" % currentVersion)
                        if currentVersion.startswith("8.1.7"):
                            self.step.genInfo(bb1[-1])
                            bb2 = bb1[-1].replace('\r', '')
                        elif currentVersion.startswith("8.2"):
                            self.step.genInfo(bb1[-4])
                            bb2 = bb1[-4].replace('\r', '')
                        else:
                            self.step.genInfo(bb1[-3])
                            bb2 = bb1[-3].replace('\r', '')
                        assert_equal(bb2, '30')
                    break

        self.step.genStep("Bring UP SP tunnel UP between SP1 and SP2 with appropriate overlay.")
        self.step.genInfo("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        list(map(lambda x: self.verifyTunnelsUpCount(x, max_tun=2), self.spsessions))

        self.step.genStep("Configure SP to Redistribute Ecorg peers routes to OSPF with tag 25")
        if self.version821:
            self.sp2.createRoutemapOSPF(self.sps[1], self.drive_data["rtmapname"][1], map_type="ospf-out",
                                        src_proto="local", ospf_tag="25", action="permit")
            self.spsessions[1].execute('ospf redistribute route-map %s outbound' % self.drive_data["rtmapname"][1])
        else:
            self.sp2.config_SP_OSPF(["ospf redistribute subnet-share", "ospf redistribute route-type shared 1","ospf redistribute route-tag shared 25"])
        time.sleep(5)
        self.step.genStep(("Check " + lab_credentials.get('ip_3104') + "/24 route tag on VR3 (show ip ospf database)-It should be 25,not 30"))
        ret = self.cVR3.TelnetCommand('show ip ospf rib')
        self.step.genInfo(ret)
        type1 = self.VR3.parse_VR_ospf_rib(ret)
        num = type1['Total']
        for x in range(int(num)):
            if type1[x]['IP'] == (lab_credentials.get('ip_3104') + '/24'):
                if type1[x]['tag'] == '25':
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_3104') + ' tag 25. =='))
                    break
                else:
                    self.step.genInfo((' == VR3 route ' + lab_credentials.get('ip_3104') + ' tag is NOT 25. =='))
                    assert_equal(type1[x]['tag'], '25')
            else:
                if x == int(num):
                    raise AssertionError((" == Not find " + lab_credentials.get('ip_3104') + "/24 OSPF route in VR3 route table == "))

    def configLabelsOnSP(self):
        self.step.genStep('Configure Interface labels on appliances')
        for i, sess in enumerate(self.spsessions):
            script = self.sps[i]['init_script'].split('\r\n')
            create_cmd = [x for x in script if 'system router' in x and 'outbound-max-bw' in x]
            self.step.genInfo('create_cmd are %s' % create_cmd)
            route_name_lan = [create_cmd[0].split()[2], create_cmd[1].split()[2]]
            route_name_wan = [create_cmd[2].split()[2], create_cmd[3].split()[2]]
            # rtr1-lan0, rtr2-lan1, rtr3-wan0, rtr4-wan1
            lan_ips = [create_cmd[0].split()[4], create_cmd[1].split()[4]]
            wan_ips = [create_cmd[2].split()[4], create_cmd[3].split()[4]]
            sess.execute("system router %s ip %s label %s" % (route_name_lan[0], lan_ips[0], self.lan_labels[self.drive_data['lan_labels'][1]]))
            sess.execute("system router %s ip %s label %s" % (route_name_lan[1], lan_ips[1], self.lan_labels[self.drive_data['lan_labels'][0]]))

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.label_mpls]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[0], wan_ips[0], self.wan_labels[self.label_mpls]))
                if loop_time == 20:
                    self.step.genInfo("Config wan0 label failed.")
                    assert_false('not a valid label' in response_tmp)

            response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.label_inet]))
            loop_time = 0
            while 'not a valid label' in response_tmp:
                time.sleep(20)
                loop_time = loop_time + 1
                response_tmp = sess.execute("system router %s ip %s label %s" % (
                route_name_wan[1], wan_ips[1], self.wan_labels[self.label_inet]))
                if loop_time == 20:
                    self.step.genInfo("Config wan1 label failed.")
                    assert_false('not a valid label' in response_tmp)

            sess.execute("shaper outbound wan max-bandwidth 50000")
            sess.execute("shaper inbound wan max-bandwidth 50000")
            sess.execute("system auto-subnet add-local-lan enable")
            sess.execute("system auto-subnet add-local-wan enable")

    def configOverlay(self, data=""):
        # Config label
        self.configLabelsOnSP()
        # Add acl
        self.step.genInfo("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        deleteTunnel(self.spsessions)
        if data == "":
            data = {"name": "test_overlay", "match": {"acl":self.acl_name},
                    "useBackupOnBrownout": False,  # Blackout:False ; Brownout:True
                    "overlayFallbackOption": 1,  # 1-Pass through, 3-Drop
                    "bondingPolicy": 1,
                    "wanPorts": {"primary": [str(self.wan_labels[self.label_mpls])],  # ,str(self.wan_labels[self.drive_data['wan_labels'][1]])
                                "backup": [],
                                }
                    }
        self.ol_id = self.gmsrest.addOverlay(data)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['ospfreg-ecva', 'ospfreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=self.ol_id)

    def tearDown(self):
        if self.version821:
            self.sp1.delRoutemap(self.spsessions[0])
            self.sp2.delRoutemap(self.spsessions[1])
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.cVR1.TelnetList(['config t', 'no router ospf 1', 'no interface Loopback12', 'exit'])
        # 'no ip route <redacted-ip> 255.255.255.0 <redacted-ip> tag 30',
        self.cVR3.TelnetList(['config t', 'no router ospf 1', 'exit'])
        self.ospfc=['system auto-subnet ospf-redistribute disable', 'system auto-subnet bgp-redistribute disable',
                    'ospf redistribute route-tag shared 0', 'bgp disable', 'ospf disable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp2.config_SP_OSPF(self.ospfc)
        self.cVR1.TelnetClose()
        self.cVR3.TelnetClose()
        self.spsessions[0].close() 
        self.spsessions[1].close()
