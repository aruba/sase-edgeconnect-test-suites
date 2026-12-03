from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
#from templates.vxoa.system_vxoa_vrf_temp import SystemVxoaVRFTemp
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import gmsCliHelper

class FIPSSystemVxoaSshEncryptHashAlgoTemp(SystemVxoaTemp, FlowsHelpers):
    """
    This is a VRF template for ssh encryption and hash algo testcases

    author: mchavda
    """
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.sps = [ApMgmGlobals.getApplianceByIndex('ecxs'), ApMgmGlobals.getApplianceByIndex('ecmp')]
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.traffic_src1 = self.drive_data['traffic_src'][0]
        self.traffic_src2 = self.drive_data['traffic_src'][1]
        self.traffic_dst1 = self.drive_data['traffic_dst'][0]
        self.traffic_dst2 = self.drive_data['traffic_dst'][1]
        self.flow_src_ip1 = self.drive_data['flow_src_ip'][0]
        self.flow_src_ip2 = self.drive_data['flow_src_ip'][1]
        self.flow_dst_ip1 = self.drive_data['flow_dst_ip'][0]
        self.flow_dst_ip2 = self.drive_data['flow_dst_ip'][1]
        self.dnat_dest_ip1 = self.drive_data["dnat_dest_ip"][0]
        self.dnat_dest_ip2 = self.drive_data["dnat_dest_ip"][1]
        self.BIO1 = self.drive_data["BIO"][0]
        self.ports = self.drive_data['ports']
        self.dnat_rule_id = self.drive_data['dnat_rule_id']
        self.snat_ip = self.drive_data['snat_ip']
        self.apply_vrf_interface1 = self.drive_data["apply_vrf_interface"][0]
        self.apply_vrf_interface2 = self.drive_data["apply_vrf_interface"][1]
        #self.tgs_name = [self.traffic_src1, self.traffic_src2, self.traffic_dst1, self.traffic_dst2]
        self.tgs_name = [self.traffic_src1]
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        self.all_src_sess = []
        self.all_dst_sess = []
        self.src_sess1 = self.tgs[0]['tgsess']
        self.all_src_sess.append(self.src_sess1)
        self.src_ip1 = self.tgs[0]['datapath_ip']
        # self.dst_sess1 = self.tgs[1]['tgsess']
        # self.all_dst_sess.append(self.dst_sess1)
        # self.dst_ip1 = self.tgs[1]['datapath_ip']

        self.gms_session = gmsCliHelper.createGmsCliSession()
        self.nepks = [self.getApplianceID(self.sp1['name']), self.getApplianceID(self.sp2['name'])]
        self.cipher_ctr = self.drive_data['cipher_ctr']
        self.cipher_cbc = self.drive_data['cipher_cbc']
        self.cipher_gcm = self.drive_data['cipher_gcm']
        self.non_default_ciphers = self.drive_data['non_default_ciphers']
        self.default_macs = self.drive_data['default_macs']
        self.non_default_macs = self.drive_data['non_default_macs']
        self.ssh_server_str = self.drive_data['ssh_server_str']
        self.vlan_inf = self.drive_data['vlan_inf']
        #self.sp1_lan0_ip = self.tb_params['ecva-lan0']
        self.sp1_wan1_ip = self.tb_params['ecva_wan1_ip']
        #self.sp2_lan0_ip = self.tb_params['ecvb-lan0']

        self.init()  # Testcase specific init will override this
        self.skip_errors = True
        self.step.genInfo("Completed Initial setup")

    def sshServerConfig(self, session, ciphers):
        """
        ciphers: list of cipher suites ex: [aes256-ctr,aes192-ctr,aes128-ctr]
        type: list
        """
        self.step.genStep("Configure ssh server")
        cmd = "ssh server encryption-algos"
        for cipher in ciphers:
            cmd += ' '+cipher
        self.step.genInfo(cmd)
        self.step.genInfo("CMD: {}".format(cmd))
        ret = session.execute('conf t')
        self.step.genInfo(ret)
        # After configuring ssh server algo, Active sessions will expire
        # Need to do ssh again to get into appliance cli
        ret = session.execute(cmd)
        self.step.genInfo(ret)

    def sshServerMacsConfig(self, session, macs):
        """
        macs: list of hmacs algo ex: [hmac-sha1,hmac-sha2-256,hmac-sha2-512]
        type: list
        """
        self.step.genStep("Configure ssh server mac algo")
        cmd = "ssh server mac-algos"
        for mac in macs:
            cmd += ' '+mac
        self.step.genInfo(cmd)
        self.step.genInfo("CMD: {}".format(cmd))
        ret = session.execute('conf t')
        self.step.genInfo(ret)
        # After configuring ssh server macs algo, Active sessions will expire
        # Need to do ssh again to get into appliance cli
        ret = session.execute(cmd)
        self.step.genInfo(ret)

    def verifySshServerConfig(self, sp=None, ciphers=None):
        self.step.genStep("Verify SSH server Ciphers on appliance")
        if sp is None:
            sp = self.allspsessions[0]
        data_activeDomains = sp.execute("show ssh server")
        domains_data = data_activeDomains.split('\n')
        flag = []
        for line in domains_data:
            if self.ssh_server_str[0] in line:
                for en in ciphers:
                    if en in line:
                        self.step.genInfo("SSH server Ciphers: {} found".format(en))
                        flag.append(True)

        assert_true(all(flag) and len(flag) == len(ciphers))

    def verifySshServerMacs(self, sp=None, macs=None):
        self.step.genStep("Verify SSH server MACs on appliance")
        if sp is None:
            sp = self.allspsessions[0]
        data_activeDomains = sp.execute("show ssh server")
        domains_data = data_activeDomains.split('\n')
        flag = []
        for line in domains_data:
            if self.ssh_server_str[1] in line:
                for en in macs:
                    if en in line:
                        self.step.genInfo("SSH server MACs: {} found".format(en))
                        flag.append(True)
        assert_true(all(flag) and len(flag) == len(macs))

    def sshLogInToAppliance(self, session, sp, cipher=None, hash_alog=None, timeout=30, cipher_error=False, mac_error=False):
        self.step.genStep('SSH to appliance from tg or wanem with supported cipher suite and hash algo')
        cmd = "sshpass -p {0} ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no {1}@{2}".format(sp['password'], sp['login'], sp['mgmt_addr'])
        if cipher is not None:
            cmd += " -c {0}".format(cipher)
        if hash_alog is not None:
            cmd += " -m {0}".format(hash_alog)
        self.step.genInfo(cmd)
        output = session.execute(cmd, timeout=timeout)
        #self.find_pattern_captured_tshark(tg_name='fip3-tga', pattern="FIPS(enabled)", pattern_present=True, protocol='ssh')
        #self.find_pattern_captured_tshark(tg_name='fip3-tga', pattern="Packet size limited during capture: SSH truncated", pattern_present=True, protocol='ssh')
        #self.find_pattern_captured_tshark(tg_name='fip3-tga', pattern="encryption_algorithms_client_to_server string:", pattern_present=False, protocol='ssh')

        if cipher_error:
            self.step.genInfo(output)
            assert_true(self.verifyCipherErrorPrompt(output))
        elif mac_error:
            self.step.genInfo(output)
            assert_true(self.verifyMacErrorPrompt(output))
        else:
            self.verifyPrompt(sp, output)
            time.sleep(5)
            ret = session.execute('en', timeout=timeout)
            self.step.genInfo("CLI: %s" % ret)
            assert_true('{} #'.format(sp['name']) in ret)

    def sshLogOutToAppliance(self, session):
        self.step.genInfo("Exit ssh")
        session.execute('exit', timeout=10)

    def verifyPrompt(self, sp, output):
        lines = output.split('\n')
        flag = False
        if '{} >'.format(sp['name']) in lines[-1]:
                flag = True
        if flag:
            self.step.genInfo("Successfully logged in")

    def verifyCipherErrorPrompt(self, output):
        lines = output.split('\n')
        for line in lines:
            if 'no matching cipher found' in line:
                return True
        return False

    def verifyMacErrorPrompt(self, output):
        lines = output.split('\n')
        for line in lines:
            if 'no matching MAC found' in line:
                return True
        return False

    def updateMGMTServices(self, applianceName, service='sshd', srcinterface='any'):
        self.step.genStep("Update management service sshd interface")
        ###
        # updateMGMTServices(applianceName, sshd="lan0", netflow="mgmt0")
        ###
        mgmt_config = self.getMgmtServices(applianceName)
        mgmt_config[service].update({"srcinf": srcinterface})
        nepk = self.getApplianceID(applianceName)
        postGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk, mgmt_config)
        time.sleep(10)

    def getMgmtServices(self, applianceName):
        """
        Get Mgmt Services
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk)
        return results

    def addloopback(self, sp, inf, ipaddr, mask, admin=True, label="", zone=None):
        self.step.genStep("Add loopback interfacce")
        data_loopback = {inf: {"nmask": mask, "zone": zone, "admin": admin, "label": label, "ipaddr": ipaddr}}
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, data_loopback)
        self.step.genInfo(ret)

    def deleteLoopback(self, sp):
        self.step.genStep("Delete loopback interfacce")
        nepk = self.getApplianceID(sp['name'])
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_LOOPBACK % nepk, {})
        self.step.genInfo(ret)

    def configureVlanOnTg(self, tg, vlan_id, tg_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan 100 for eth1 interface on TG")
        tg.execute('sudo modprobe 8021q')
        tg.execute('lsmod | grep 8021q')
        tg.execute('sudo vconfig add eth1 %s' % vlan_id)
        tg.execute('ifconfig eth1.%s %s/24 up' % (vlan_id, tg_vlan_ip))
        tg.execute('route add default gw %s eth1.%s' % (sp_vlan_ip, vlan_id))

    def removeVlanOnTg(self, tg, vlan_id, sp_vlan_ip):
        self.step.genStep("Remove vlan 100 for eth1 interface on TG")
        tg.execute('route del default gw %s eth1.%s' % (sp_vlan_ip, vlan_id))
        tg.execute('sudo vconfig rem eth1.%s' % vlan_id)

    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan 100 for eth1 interface on wanem")
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add eth1 %s' % vlan_id)
        wanem_sess.execute('ifconfig eth1.%s %s/24 up' % (vlan_id, wanem_vlan_ip))
        self.step.genStep("Add static route on Wanem")
        wanem_sess.execute('route add %s gw %s eth1.%s' % (sp_vlan_ip, wanem_vlan_ip, vlan_id))
        #tg.execute('ip route add <redacted-ip> via <redacted-ip> dev eth1.100')

    def removeVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Remove static route on Wanem")
        wanem_sess.execute('route del %s gw %s eth1.%s' % (sp_vlan_ip, wanem_vlan_ip, vlan_id))
        #tg.execute('ip route del <redacted-ip> via <redacted-ip> dev eth1.100')
        self.step.genStep("Remove vlan 100 for eth1 interface on TG")
        wanem_sess.execute('sudo vconfig rem eth1.%s' % vlan_id)

    def after(self):
        pass

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            #self.updateMGMTServices(self.sp1['name'], service='sshd', srcinterface='any')
            self.after()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
