import time

from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from templates.vxoa.system_vxoa_temp import SystemVxoaTemp
import re
import json
import os

class SystemDSCPPerfInterfaceTemp(SystemVxoaTemp, unittest.TestCase):
    def init(self):
        pass

    def setUp(self):
        self.base_init()
        self.newlabelname = 'customlabel'
        self.newlabelid = "11"
        self.tdumpfile = '/var/tcpdumpfile'
        self.tdumpjsonfile = '/var/tdump.json'
        self.jsonfilename = 'tdump.json'
        self.datalen = 916
        self.vlan_inf = self.drive_data['vlan_inf']
        self.wanem_vlan_ip1 = self.vlan_inf[1]
        self.wanem_vlan_ip2 = self.vlan_inf[2]
        self.sp1_vlan_ip = self.vlan_inf[0]
        self.sp2_vlan_ip = self.vlan_inf[3]
        self.vlan_100 = "100"
        self.vlan_200 = "200"
        self.wan_int = self.dep_interfaces[0]
        self.wan_label = self.dep_labels[0]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.src_ip = self.tb_para['autovrf7-ecva-wan0']
        self.dst_ip = self.tb_para['autovrf7-ecvb-wan0']
        self.src_ip2 = self.tb_para['autovrf7-ecva-wan1']
        self.dst_ip2 = self.tb_para['autovrf7-ecvb-wan1']
        self.spb_lan2 = self.tb_para['ecvb-lan2-ip']
        self.tg_client = createSpecificTgInfos(['autovrf7-tga1'], 'full')[0]
        self.tg_server = createSpecificTgInfos(['autovrf7-tgb1'], 'full')[0]
        self.wanemsession = createWanemCliSession()
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]
        self.tunnel_names = ['a2b', 'b2a']
        self.orig_label_cmd = None
        self.ol_tunnel = self.drive_data['overlay_tunnel'][0]
        self.underlay_tunnels = self.drive_data['underlay_tunnels']
        self.gw = self.drive_data['gateway'][0]
        self.primary_udl_tunnel = self.underlay_tunnels[0]
        self.backup_udl_tunnel = self.underlay_tunnels[1]
        self.dscp_map = {
                            'af11': {
                                'decimal': '10',
                                'hex8bit': '28',
                                'dec8bit': '40'
                            },
                            'af12': {
                                'decimal': '12',
                                'hex8bit': '30'
                            },
                            'cs2': {
                                'decimal': '16',
                                'hex8bit': '40'
                            },
                            'cs6': {
                                'decimal': '48',
                                'hex8bit': 'C0'
                            }
        }
        self.init()
        self.enableSubnetSharing(self.sps)

    def AddDSCPOverride(self, wan_int, fromDscp, toDscp, priority=None, dscp_override_data=None, sp=None):
        self.step.genInfo("Configuring DSCP Override per interface")
        if sp is None:
            sp = self.sps[0]
        if priority is None:
            priority = 10
        if dscp_override_data is None:
            dscp_override_data = {
                wan_int: [{
                    "priority": priority,
                    "fromDscp": fromDscp,
                    "toDscp": toDscp,
                    "enable": True,
                    "comment": "",
                    "ifname": wan_int
                }]
            }
        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, sp)
        self.step.genInfo("Configuring DSCP Override per interface Completed")
        self.step.genInfo("Waiting for 5 secs")
        time.sleep(5)

    def AddDSCPOverridefromOrch(self, wan_int, fromDscp, toDscp, priority=None, dscp_override_data=None, sp=None):
        self.step.genInfo("Configuring DSCP Override per interface from Orchestrator")
        if sp is None:
            sp = self.sps[0]
        if priority is None:
            priority = 10
        if dscp_override_data is None:
            dscp_override_data = {
                wan_int: [{
                    "priority": priority,
                    "fromDscp": fromDscp,
                    "toDscp": toDscp,
                    "enable": True,
                    "comment": "",
                    "ifname": wan_int
                }]
            }
        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        postGmsRestSession(GmsRestURL.DSCP_OVERRIDE % str(nepk), dscp_override_data)
        self.step.genInfo("Configuring DSCP Override per interface from Orchestrator Completed")
        self.step.genInfo("Waiting for 5 secs")
        time.sleep(5)

    def AddMultipleDSCPOverride(self, wan_ints, fromDscps, toDscps, priorities, sp=None):
        self.step.genInfo("Configuring DSCP Override per interface for multiple interfaces")
        if sp is None:
            sp = self.sps[0]
        dscp_override_data = {}
        for index, wan_int in enumerate(wan_ints):
            data = {
                    "priority": priorities[index],
                    "fromDscp": fromDscps[index],
                    "toDscp": toDscps[index],
                    "enable": True,
                    "comment": "",
                    "ifname": wan_int
                }
            if wan_int not in dscp_override_data:
                dscp_override_data[wan_int] = []
            dscp_override_data[wan_int].append(data)

        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, sp)
        self.step.genInfo("Configuring DSCP Override per interface for multiple interfaces Complete")
        self.step.genInfo("Waiting for 5 secs for config to get applied")
        time.sleep(5)

    def AddMultipleDSCPOverridefromOrch(self, wan_ints, fromDscps, toDscps, priorities, sp=None):
        self.step.genInfo("Configuring DSCP Override per interface for multiple interfaces from Orchestrator")
        if sp is None:
            sp = self.sps[0]
        dscp_override_data = {}
        for index, wan_int in enumerate(wan_ints):
            data = {
                    "priority": priorities[index],
                    "fromDscp": fromDscps[index],
                    "toDscp": toDscps[index],
                    "enable": True,
                    "comment": "",
                    "ifname": wan_int
                }
            if wan_int not in dscp_override_data:
                dscp_override_data[wan_int] = []
            dscp_override_data[wan_int].append(data)

        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        postGmsRestSession(GmsRestURL.DSCP_OVERRIDE % str(nepk), dscp_override_data)
        self.step.genInfo("Configuring DSCP Override per interface for multiple interfaces from Orchestrator Complete")
        #appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, sp)
        self.step.genInfo("Waiting for 5 secs")
        time.sleep(5)

    def starthping3(self, tg_client=None, tg_server=None, target_ip=None, data_size=None, tosVal=None, count=0):
        if data_size is None:
            data_size = self.datalen
        if tg_client is None:
            tg_client = self.tg_client
        if tg_server is None:
            tg_server = self.tg_server
        if target_ip is None:
            target_ip = tg_server['datapath_ip']
        self.step.genInfo('Starting hping3 from client_ip {} to server_ip {}'.format(tg_client['datapath_ip'], target_ip))
        cmd = 'hping3 -1 ' + target_ip
        if data_size:
            cmd += ' -d %s' % data_size
        if tosVal:
            if tosVal in self.dscp_map:
                tosVal = self.dscp_map[tosVal]['hex8bit']
            cmd += ' -o %s' % tosVal
        if count:
            cmd += ' -c %s' % count
        fhping = 'nohup_hping3.out'
        tg_client['tgsess'].execute('echo >%s' % fhping)
        tg_client['tgsess'].execute('nohup {} > {} &'.format(cmd, fhping))
        self.step.genInfo("hping3 started from client")
        self.step.genInfo(cmd)

    def startpingfromAppliance(self, sp, src_interface, server_tg_info, data_size=None, count=None, tosVal=None):
        if data_size is None:
            data_size = self.datalen
        self.step.genInfo('ping from appliance {} to server_ip {}'.format(sp['name'],
                                                                           server_tg_info['datapath_ip']))
        cmd = 'ping -I ' + src_interface + ' ' + server_tg_info['datapath_ip']
        if data_size:
            cmd += ' -s %s' % data_size
        if count:
            cmd += ' -c %s' % count
        if tosVal:
            if tosVal in self.dscp_map:
                tosVal = self.dscp_map[tosVal]['dec8bit']
            cmd += ' -Q %s' % tosVal
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        resp = spsession_shell.execute("nohup %s &" % cmd)
        self.step.genInfo("ping started from appliance")
        self.step.genInfo(cmd)
        applianceShellToCli(spsession_shell)

    def stoppingfromAppliance(self, sp):
        self.step.genInfo("Stopping ping from appliance")
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        stop_cmd = "killall ping"
        resp = spsession_shell.execute(stop_cmd)
        applianceShellToCli(spsession_shell)
        self.step.genInfo("Ping stopped from appliance")

    def stophping3(self, client_tg_info):
        self.step.genInfo("Stopping hping3 from client %s" % client_tg_info['datapath_ip'])
        cmd = "killall hping3"
        client_tg_info['tgsess'].execute(cmd)
        self.step.genInfo("hping3 stopped from %s" % client_tg_info['datapath_ip'])

    def startPacketCaptureOnTG(self, tg, timeout=30, capture_int=None, src_ip=None, dst_ip=None, tdumpfile=None, capture_min_datasize=None):
        if tdumpfile is None:
            tdumpfile = self.tdumpfile
        tcpcap_cmd = 'tcpdump -vv -w {}'.format(tdumpfile)
        if capture_int:
            tcpcap_cmd += ' -i %s' % capture_int
        if src_ip and dst_ip:
            tcpcap_cmd += ' src %s and dst %s' % (src_ip, dst_ip)
        elif src_ip:
            tcpcap_cmd += ' src %s' % src_ip
        elif dst_ip:
            tcpcap_cmd += ' dst %s' % src_ip
        if capture_min_datasize:
            tcpcap_cmd += ' and greater %s' % capture_min_datasize
        tcpcap_cmd = 'nohup %s &' % tcpcap_cmd
        tgsess = tg['tgsess']
        tgsess.execute('rm -f %s' % tdumpfile)
        self.step.genInfo("Starting tcpdump capture on tg %s: %s" % (tg['name'], tcpcap_cmd))
        resp = tgsess.execute(tcpcap_cmd)
        # time.sleep(timeout)
        # self.step.genInfo("Stopping tcpdump capture on tg")
        # tgsess.execute("killall tcpdump")
        # tgsess.execute("ls %s" % tdumpfile)
        return tdumpfile

    def startPacketCapture(self, sp, timeout=30, capture_int=None, src_ip=None, dst_ip=None, tdumpfile=None, capture_min_datasize=None):
        if tdumpfile is None:
            tdumpfile = self.tdumpfile
        tcpcap_cmd = 'tcpdump -vv -w {}'.format(tdumpfile)
        if capture_int:
            tcpcap_cmd += ' -i %s' % capture_int
        if src_ip and dst_ip:
            tcpcap_cmd += ' src %s and dst %s' % (src_ip, dst_ip)
        elif src_ip:
            tcpcap_cmd += ' src %s' % src_ip
        elif dst_ip:
            tcpcap_cmd += ' dst %s' % src_ip
        if capture_min_datasize:
            tcpcap_cmd += ' and greater %s' % capture_min_datasize
        tcpcap_cmd = 'nohup %s &' % tcpcap_cmd
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        spsession_shell.execute('rm -f %s' % tdumpfile)
        self.step.genInfo("Starting tcpdump capture on Appliance %s: %s" % (sp['name'], tcpcap_cmd))
        resp = spsession_shell.execute(tcpcap_cmd)
        applianceShellToCli(spsession_shell)
        return tdumpfile

    def stopPacketCapture(self, sp):
        self.step.genInfo("Stopping packet capture on Appliance %s" % sp['name'])
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        stop_cmd = "killall tcpdump"
        resp = spsession_shell.execute(stop_cmd)
        applianceShellToCli(spsession_shell)
        self.step.genInfo("Stopped packet capture on Appliance %s" % sp['name'])

    def stopPacketCaptureOnTG(self, tg):
        self.step.genInfo("Stopping packet capture on tg")
        stop_cmd = "killall tcpdump"
        resp = tg['tgsess'].execute(stop_cmd)
        self.step.genInfo("Stopped packet capture on TG")

    def scp_file_from_appliance_to_tg(self, sp, sp_filepath, tg, tg_filepath):
        self.step.genInfo("SCP tcpdump capture file from appliance to TG")
        ret = tg['tgsess'].execute("rm -f %s" % tg_filepath)
        self.step.genInfo(ret)
        ret = tg['tgsess'].execute("ls -l %s" % tg_filepath)
        self.step.genInfo(ret)
        spsession_shell = self.spsession[sp['name']]
        applianceCliToShell(spsession_shell)
        scp_cmd = "sshpass -p %s scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no %s %s@%s:%s" % (tg['password'], sp_filepath, tg['login'], tg['mgmt_addr'], tg_filepath)
        ret = spsession_shell.execute(scp_cmd)
        self.step.genInfo(ret)
        ret = tg['tgsess'].execute("ls -l %s" % tg_filepath)
        self.step.genInfo(ret)
        rm_cmd = "echo >%s" % sp_filepath
        ret = spsession_shell.execute(rm_cmd)
        self.step.genInfo(ret)
        applianceShellToCli(spsession_shell)
        self.step.genInfo("SCP tcpdump capture file from appliance to TG completed")
        return tg_filepath

    def convert_pcap_to_json_on_tg(self, tg, tdumpfile, jsondumpfile=""):
        if not jsondumpfile:
            jsondumpfile = self.tdumpjsonfile
        cmd = 'tshark -Vr %s -T json > %s' % (tdumpfile, jsondumpfile)
        ret = tg['tgsess'].execute(cmd)
        self.scp_file_from_tg(tg, jsondumpfile, self.jsonfilename)
        assert_true(os.stat(self.jsonfilename).st_size > 0,
                    "No packets captured, %s file is empty" % self.jsonfilename)
        f = open(self.jsonfilename)
        jsondata = json.load(f)
        f.close()
        #matching for the json content, ignoring any system warnings
        # lines = ' '.join(ret.split('\r\n'))
        # jsondata = re.sub(r'^.*?\[', '[', lines)
        # if not jsondata:
        #     assert_true(False, "tshark didn't return any json content")
        #assert jsondata, "tshark didn't return any json content"
        return jsondata

    def PingandCaptureJson(self,tg_client=None, tg_server=None, target_ip=None, pingwith_tos=None, sp=None, tg=None, capture_int=None, capture_src=None, capture_dst=None, capture_duration=30, capture_min_datasize=None, filter_udp_len=None, filter_icmp_len=None, starthping3=True):
        if tg_client is None:
            tg_client = self.tg_client
        if tg_server is None:
            tg_server = self.tg_server
        if capture_int is None:
            capture_int = self.wan_int
        if capture_src is None:
            capture_src = self.src_ip
        if capture_dst is None:
            capture_dst = self.dst_ip
        if sp is None and tg is None:
            sp = self.sp1

        if sp:
            tcpdumpfile = self.startPacketCapture(sp, capture_int=capture_int, src_ip=capture_src, dst_ip=capture_dst, capture_min_datasize=capture_min_datasize)
        else:
            tcpdumpfile = self.startPacketCaptureOnTG(tg, capture_int=capture_int, src_ip=capture_src, dst_ip=capture_dst, capture_min_datasize=capture_min_datasize)

        if starthping3:
            if target_ip is None:
                self.starthping3(tg_client=tg_client, tg_server=tg_server, tosVal=pingwith_tos)
            else:
                self.starthping3(tg_client=tg_client, target_ip=target_ip, tosVal=pingwith_tos)
        time.sleep(capture_duration)
        if sp:
            self.stopPacketCapture(sp)
            self.scp_file_from_appliance_to_tg(sp, tcpdumpfile, tg_client, self.tdumpfile)
            capdata = self.convert_pcap_to_json_on_tg(tg_client, self.tdumpfile, self.tdumpjsonfile)

        else:
            self.stopPacketCaptureOnTG(tg)
            capdata = self.convert_pcap_to_json_on_tg(tg, tcpdumpfile, self.tdumpjsonfile)
        # capdata = json.loads(jsondata)
        assert_true(capdata, "Json file did not have any captured data.")
        if filter_udp_len:
            tempdata = []
            for i in range(len(capdata)):
                try:
                    if int(capdata[i]['_source']['layers']['udp']['udp.length']) == filter_udp_len:
                        tempdata.append(capdata[i])
                except KeyError as e:
                    continue
            capdata = tempdata
        elif filter_icmp_len:
            tempdata = []
            for i in range(len(capdata)):
                try:
                    if int(capdata[i]['_source']['layers']['icmp']['data']['data.len']) == filter_icmp_len:
                        tempdata.append(capdata[i])
                except KeyError as e:
                    continue
            capdata = tempdata
        assert capdata, "ERROR: could not capture any matching packets"
        return capdata

    def verifyCaptureDSCPvalues(self, capdata, exp_dscp_val, exp_ecn_bit=None):
        for i in range(len(capdata)):
            act_dscp_val = capdata[i]['_source']['layers']['ip']['ip.dsfield_tree']['ip.dsfield.dscp']
            assert_equal(act_dscp_val, exp_dscp_val,
                         "actual dscp value %s is not as expected dscp value %s" % (act_dscp_val, exp_dscp_val))
            if exp_ecn_bit:
                act_ecn_bit = capdata[i]['_source']['layers']['ip']['ip.dsfield_tree']['ip.dsfield.ecn']
                assert_equal(act_ecn_bit, exp_ecn_bit,
                             "actual dscp value %s is not as expected dscp value %s" % (act_ecn_bit, exp_ecn_bit))
        return


    def scp_file_from_tg(self, tg, remote_filepath, local_filepath):
        command = "scp -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no -r %s@%s:%s %s" % (tg['login'], tg['mgmt_addr'], remote_filepath, local_filepath)
        child = pexpect.spawn(command, timeout=180)
        self.step.genInfo('scp command %s' % command)
        i = child.expect(['assword:', r"yes/no"], timeout=60)
        if i == 1:
            child.sendline("yes")
            child.expect("assword:", timeout=60)
        child.sendline(tg['password'])
        data = child.read()
        self.step.genInfo(data)
        child.close()

    def getDSCPOverride(self, sp=None):
        if sp is None:
            sp=self.sps[0]
        resp = applianceGetBySp(RestURL.DSCP_OVERRIDE, sp)
        return resp

    def deleteDSCPOverride(self, priority=None, sp=None):
        if sp is None:
            sp=self.sps[0]
        if priority is None:
            dscp_override_data = {}
        else:
            dscp_override_data = self.getDSCPOverride(sp)
            if not dscp_override_data:
                return
            for wan_int in dscp_override_data:
                count=0
                matched = 0
                for data in dscp_override_data[wan_int]:
                    if data['priority'] == int(priority):
                        if len(dscp_override_data[wan_int]) == 1:
                            del dscp_override_data[wan_int]
                        else:
                            dscp_override_data[wan_int].pop(count)
                        matched = 1
                        break
                    count += 1
                if matched:
                    break
        appliancePostBySp(RestURL.DSCP_OVERRIDE, dscp_override_data, sp)

    def deleteDSCPOverridefromOrch(self, priority=None, sp=None):
        if sp is None:
            sp = self.sps[0]
        if priority is None:
            dscp_override_data = {}
        else:
            dscp_override_data = self.getDSCPOverride(sp)
            if not dscp_override_data:
                return
            for wan_int in dscp_override_data:
                count = 0
                matched = 0
                for data in dscp_override_data[wan_int]:
                    if data['priority'] == int(priority):
                        if len(dscp_override_data[wan_int]) == 1:
                            del dscp_override_data[wan_int]
                        else:
                            dscp_override_data[wan_int].pop(count)
                        matched = 1
                        break
                    count += 1
                if matched:
                    break

        nepk = self.gmsrest.getAppliancesNepk(sp['name'])
        postGmsRestSession(GmsRestURL.DSCP_OVERRIDE % str(nepk), dscp_override_data)

    def deleteTunnel(self, spsessions, wait_time=5):
        """
        Delete tunnel(s)
        spsessions: sessions connected to appliances
        """
        for spsession in spsessions:
            response = spsession.execute("show tunnel summary").split('\r\n')
            for res in response[2:]:
                # Skip the separator line
                data = res.split()
                if data[1] != '-----':
                    printCliError(spsession.execute("no interface tunnel %s" % data[0]))
            spsession.execute('write memory')
        logging.info(
            "Wait a few seconds to avoid error '% Tunnel still exists in tunneld.' when try to create new tunnel")
        time.sleep(wait_time)

    def createTunnels(self, tunnel_type):
        spa_wan0 = self.src_ip
        spd_wan0 = self.dst_ip
        self.step.genStep("Delete original tunnels")
        self.deleteTunnel(self.allspsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        tunnel_names = self.tunnel_names
        #for i, sess in enumerate([self.allspsessions[1], self.allspsessions[3]]):
        for i, sess in enumerate(self.allspsessions):
            local_ip = spa_wan0 if i == 0 else spd_wan0
            remote_ip = spd_wan0 if i == 0 else spa_wan0
            if tunnel_type == 'ipsec':
                sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tunnel_names[i], local_ip, remote_ip))
                sess.execute("interface tunnel %s ipsec enable" % tunnel_names[i])
            else:
                sess.execute("interface tunnel %s create %s %s 32 auto %s" % (tunnel_names[i], local_ip, remote_ip, tunnel_type))
            sess.execute("interface tunnel %s admin up" % tunnel_names[i])

        return tunnel_names

    def verifyTunnelStatus(self, loop=30, interval=20):
        self.step.genStep('Verify that tunnel state changes to up')
        for sess in self.allspsessions:
            for i in range(loop):
                response = getTunnelInfo(sess)
                if response['Oper'] == 'Up - Active' or response['Oper'] == 'Up - Active - Idle':
                    return True
                self.step.genInfo('Wait for 10 seconds.')
                time.sleep(interval)
            return False

    def configRoutePolicy(self, sp, tunnel_name):
        spsess = self.spsession[sp['name']]
        self.step.genStep('Deleting existing route policies on %s' % sp['name'])
        deleteRoutePolicies(spsess)
        self.step.genStep('Add route policy on %s' % sp['name'])
        spsess.execute('route-map map1 10 match matchstr any')
        spsess.execute('route-map map1 10 set tunnel %s if-down pass-through' % tunnel_name)
        time.sleep(3)

    def rebootAppliance(self, sps=None):
        if sps is None:
            sps = self.sps
        self.step.genStep("Reboot appliance")
        for sp in sps:
            self.spsession[sp['name']].execute('wr m')
            time.sleep(10)
            self.spsession[sp['name']].execute('reboot')
            time.sleep(5)
            self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsession[sps[0]['name']]])
        self.step.genStep("Wait 45 seconds to reboot ")
        time.sleep(45)
        self.step.genStep("Regain appliance session")
        for sp in sps:
            self.spsession[sp['name']].close()
        self.allspsessions = []
        self.spsession = {}
        self.sps = ApMgmGlobals.getallAppliance()
        for sp in self.sps:
            app_sess = ApplianceSession(sp)
            self.allspsessions.append(app_sess)
            self.spsession[sp['name']] = app_sess
        self.sp1 = self.sps[0]
        self.sp2 = self.sps[1]

    def add_interfacelabel(self, labelname=None, labelid=None, wan_label=True):
        if not labelname:
            labelname = self.newlabelname
        if not labelid:
            labelid = self.newlabelid
        self.org_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        labeldata = {labelid: {"name": labelname, "active": True, "topology": 0}}
        data = self.org_labels
        if wan_label:
            data['wan'].update(labeldata)
        else:
            data['lan'].update(labeldata)
        self.step.genInfo(data)
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, data)

    def verifyLabelfromAppliance(self, sp, interface_type=None, label_name=None):
        '''
        This method is to verify the label on appliance from label name and interface type
        :param sp:
        :param interface_type: interface type eg. lan/wan
        :param label_name: label name eg. "Data"/"MPLS1"
        '''
        tail_url = RestURL.INTERFACES_LABELS + "/" + interface_type
        for i in range(10):
            lan_labels = applianceGetBySp(tail_url, sp)
            for lab_id, lab_name in list(lan_labels.items()):
                if lab_name == label_name:
                    return True
            time.sleep(30)
        self.step.genInfo("ERROR: Label %s not synced on appliance" % label_name)
        return False


    def shutdownWanemInterface(self, intf=None):
        self.step.genStep('Shut down interface on eth1 of wanem')
        if intf is None:
            intf = 'eth1'
        interfaceDownCmd = 'ifdown %s' % intf
        self.step.genInfo(interfaceDownCmd)
        self.wanemsession.execute(interfaceDownCmd)
        self.oper_status = 'Down'
        self.step.genInfo('Wait 30 seconds.')
        time.sleep(30)

    def upWanemInterface(self, intf=None):
        self.step.genStep('Up interface on eth1 of wanem')
        if intf is None:
            intf = "eth1"
        interfaceUpCmd = 'ifup %s' % intf
        self.step.genInfo(interfaceUpCmd)
        self.wanemsession.execute(interfaceUpCmd)
        self.oper_status = 'Up'
        self.step.genInfo('Wait 30 seconds.')
        time.sleep(30)

    def configurePassthroughShaped(self):
        self.step.genStep("Delete all unuseful route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Shaped")
        cmds = ["route-map map1 10 match protocol ip any any",
                "route-map map1 10 set pass-through shaped"]
        for spsession in self.allspsessions:
            for cmd in cmds:
                spsession.execute(cmd)
        return

    def configurePassthroughUnshaped(self):
        self.step.genStep("Delete all unuseful route policies")
        for spsession in self.allspsessions:
            deleteRoutePolicies(spsession)
        self.step.genStep("Add a new higher priority route policy Set Action to Pass-through-Unshaped")
        cmds = ["route-map map1 10 match protocol ip any any",
                "route-map map1 10 set pass-through unshaped"]
        for spsession in self.allspsessions:
            for cmd in cmds:
                spsession.execute(cmd)
        return

    def addSubnet(self, sp=None, data=None):
        self.step.genStep("Add subnet under route page")
        if sp is None:
            sp = self.sp2
        if data is None:
            data = {"prefix": {("0.0.0.0/0"): {
                "nhop": {self.gw: {"interface": {'wan3': {"dir": "ANY", "metric": 50}}}}}}}
        appliancePostBySp(RestURL.SUBNETS3_CONFIGURED, data, sp)
        time.sleep(5)
        routeTable = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, sp)
        self.step.genInfo(routeTable)

    def delSubnets(self, sp=None, subnets=None):
        self.step.genStep("Delete subnet under route page")
        if sp is None:
            sp = self.allspsessions[1]
        if subnets is None:
            subnets = [('no subnet 0.0.0.0/0 nexthop %s interface %s') % (self.gw, 'wan3')]
        list(map(lambda x: sp.execute(x), subnets))

    def cleanupFiles(self, sps=None, tgs=None, sp_files=None, tg_files=None):
        if sps is None:
            sps = [self.sps[0]]
        if tgs is None:
            tgs = [self.tg_client]
        if sp_files is None:
            sp_files = [self.tdumpfile]
        if tg_files is None:
            tg_files = [self.tdumpfile]
        for sp in sps:
            sess = self.spsession[sp['name']]
            for fi in sp_files:
                empty_file_cmd = 'echo >%s' % fi
                ret = sess.execute(empty_file_cmd)
                self.step.genInfo("Emptied file %s from applaince %s" % (fi, sp['name']) )
        for tg in tgs:
            for fi in tg_files:
                empty_file_cmd = 'echo >%s' % fi
                ret = tg['tgsess'].execute(empty_file_cmd)
                self.step.genInfo("Emptied file %s from tg" % fi)

    def verifyTunnelsUpCount(self, spsessions, max_tun, loops=30, interval=15, passthroughinclude=False):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        for sess in spsessions:
            enough_tunnels = False
            for i in range(loops):
                sess.execute("no cli session paging enable")
                response = sess.execute("show tunnel summary")
                count1 = response.count("Up - Active")
                count2 = response.count(("0.0.0.0"))
                if passthroughinclude:
                    count = count1
                    logging.info("%s tunnels are created and up/active." % count)
                else:
                    count = count1 - count2
                    if count > 0:
                        logging.info("%s tunnels are created and up/active except passThrough tunnels." % count)
                    else:
                        logging.info("0 tunnels are created and up/active.")
                if count >= max_tun:
                    enough_tunnels = True
                    break
                time.sleep(interval)
            assert_true(enough_tunnels, "Expected number of up tunnels are not setup.")

    def getTunnelTraffic(self, tunnel):
        result = self.allspsessions[0].execute("show tunnel %s" % tunnel)
        traffic = int(re.findall(r'LAN Rx Bytes.*?(\d+)', result)[0])
        return traffic

    def verifyTunnelTraffic(self, primary_state):
        self.step.genStep("Verify traffic is transmitted via %s." % (
            self.primary_udl_tunnel if primary_state else self.backup_udl_tunnel))
        self.step.genInfo("Get original traffic of underlay tunnels.")
        orig_pri_traffic = self.getTunnelTraffic(self.primary_udl_tunnel)
        orig_bak_traffic = self.getTunnelTraffic(self.backup_udl_tunnel)
        self.step.genInfo("Wait for 1 minute.")
        time.sleep(60)
        self.step.genInfo("Get final traffic of underlay tunnels.")
        fin_pri_traffic = self.getTunnelTraffic(self.primary_udl_tunnel)
        fin_bak_traffic = self.getTunnelTraffic(self.backup_udl_tunnel)
        pri_amount = fin_pri_traffic - orig_pri_traffic
        bak_amount = fin_bak_traffic - orig_bak_traffic
        self.step.genInfo("Traffic amount for primary underlay tunnel: %s." % pri_amount)
        self.step.genInfo("Traffic amount for backup underlay tunnel: %s." % bak_amount)
        if primary_state:
            assert_true(pri_amount > 0 and bak_amount == 0)
        else:
            assert_true(pri_amount < bak_amount)

    def enablesnmpv1v2v3(self, sp, community="public", snmpv3user=None, snmpv3password=None):
        self.step.genInfo('Enabling SNMP configurations for versions v1 v2 and v3')
        if not snmpv3user:
            snmpv3user = self.snmpv3user
        if not snmpv3password:
            snmpv3password = self.snmpv3password
        snmp_data = {
            "access": {
                "rocommunity": community
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": "public",
                "enable": False
            },
            "auto_launch": True,
            "v3": {
                "users": {
                    snmpv3user: {
                        "hash_type": "sha",
                        "auth_key": snmpv3password,
                        "self": snmpv3user,
                        "privacy_key": "",
                        "enable": True,
                        "privacy_type": "aes-128"
                    }
                }
            },
            "encAuth": True,
            "encPri": False
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)
        self.step.genInfo('Enabled SNMP configurations for SNMP versions v1, v2 and v3')

    def disablesnmpv1v2v3(self, sp):
        self.step.genInfo('Disabling SNMP configurations for SNMP versions v1, v2 and v3')
        snmp_data = {
            "access": {
                "rocommunity": ""
            },
            "listen": {
                "enable": True
            },
            "traps": {
                "trap_community": "public",
                "enable": False
            },
            "auto_launch": False,
            "encAuth": False,
            "encPri": False
        }
        appliancePostBySp(RestURL.SNMP, snmp_data, sp)
        self.step.genInfo('Disabled SNMP configurations for SNMP versions v1, v2 and v3')

    def snmp_v1_get(self, snmphost, snmp_ip, community='public'):
        self.step.genInfo('Verifying SNMPGET for v1')
        result = 0
        sResp = snmphost['tgsess'].execute(
            "snmpget -v1 -c {} {} SNMPv2-MIB::sysDescr.0".format(community, snmp_ip))
        self.step.genInfo('SNMP v1 get info {}'.format(sResp))
        if 'Ecorg Systems' in sResp:
            result = 1
            self.step.genInfo('snmpget v1 successful')
        else:
            self.step.genInfo('snmpget v1 Failed')
        return result

    def snmp_v2_get(self, snmphost, snmp_ip, community='public'):
        self.step.genInfo('Verifying SNMPGET for v2')
        result = 0
        sResp = snmphost['tgsess'].execute(
            "snmpget -v2c -c {} {} SNMPv2-MIB::sysDescr.0".format(community, snmp_ip))
        self.step.genInfo('SNMP v2 get info {}'.format(sResp))
        if 'Ecorg Systems' in sResp:
            result = 1
            self.step.genInfo('snmpget v2 successful')
        else:
            self.step.genInfo('snmpget v2 Failed')
        return result

    def snmp_v3_get(self, snmphost, snmp_ip, snmpv3user=None, snmpv3password=None):
        self.step.genInfo('Verifying SNMPGET for v3')
        if not snmpv3user:
            snmpv3user = self.snmpv3user
        if not snmpv3password:
            snmpv3password = self.snmpv3password
        result = 0
        getCmd = "snmpget -v3 -l authNoPriv -u {} -a SHA -A {} -x AES {} SNMPv2-MIB::sysDescr.0".format(snmpv3user, snmpv3password,snmp_ip)
        self.step.genInfo(getCmd)
        sResp = snmphost['tgsess'].execute(getCmd)
        self.step.genInfo('SNMP get info {}'.format(sResp))
        #Linux SEL4-VX1000A <redacted-ip>-rc1 #1 VXOA <redacted-ip>_60045 SMP Mon Jun 6 13:24:57 PDT 2016 x86_64
        if 'Ecorg Systems' in sResp:
            result = 1
            self.step.genInfo('snmpget v3 successful')
        else:
            self.step.genInfo('snmpget v3 Failed')
        return result

    def configureSyslog(self, sp, syslog_ip, min_severity='Info', facility='all'):
        self.step.genStep('Configure remote log receiver "%s" on appliance.' % syslog_ip)
        if syslog_ip is None:
            logger.error("server ip can not be None")
        server_data = []
        server_data_dict = {'self': {}, 'ip': syslog_ip}
        server_data_dict['self']['fac'] = facility
        server_data_dict['self']['min_severity'] = min_severity
        server_data.append(server_data_dict)
        appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)

    def removeSyslog(self, sp, syslog_ip):
        self.step.genStep('Remove remote log receiver "%s" on appliance.' % syslog_ip)
        #server_data = []
        #appliancePostBySp(RestURL.LOGGING_REMOTE, server_data, sp)
        appliancesess = ApplianceSession(sp)
        printCliError(appliancesess.execute("en"))
        printCliError(appliancesess.execute("no logging %s facility %s" % (syslog_ip, 'all')))

    def configureNetflowCollector(self, sp, nfcollector_ip, nfcollector_port='2055'):
        self.step.genInfo("Configure netflow collector on Appliance")
        netflow_conf = {
            "enable": True,
            "active_timeout": "1",
            "ipfix_tmplt_rfrsh_t": "10",
            "if_wan_tx": True,
            "if_wan_rx": True,
            "if_lan_tx": True,
            "if_lan_rx": True,
            "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
            },
            "ipaddr1": nfcollector_ip,
            "port1": nfcollector_port,
            "collector_type1": "netflow5"
        }
        appliancePostBySp(RestURL.NETFLOW, netflow_conf, sp)

    def removeNetflowCollector(self, sp):
        self.step.genInfo("Remove netflow collector on Appliance")
        netflow_conf = {
            "enable": False,
            "active_timeout": "1",
            "ipfix_tmplt_rfrsh_t": "10",
            "if_wan_tx": True,
            "if_wan_rx": True,
            "if_lan_tx": True,
            "if_lan_rx": True,
            "optional_ies": {
                "app_perf_ies": False,
                "zbf_ies": False
            }
        }
        appliancePostBySp(RestURL.NETFLOW, netflow_conf, sp)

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

    def AddLanRoutesOnWanem(self, wanem_sess, lan_ips, gws):
        for index in range(len(lan_ips)):
            cmd = 'ip route add %s/32 via %s' %(lan_ips[index], gws[index])
            wanem_sess.execute(cmd)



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


    def configureVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Configure vlan 100 for %s interface on wanem" % wanem_vlan_int)
        wanem_sess.execute('sudo modprobe 8021q')
        wanem_sess.execute('lsmod | grep 8021q')
        wanem_sess.execute('sudo vconfig add %s %s' % (wanem_vlan_int, vlan_id))
        wanem_sess.execute('ifconfig %s.%s %s/24 up' % (wanem_vlan_int, vlan_id, wanem_vlan_ip))
        for ip in sp_vlan_ip:
            self.step.genStep("Add static route on Wanem")
            wanem_sess.execute('route add %s gw %s %s.%s' % (ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))
        # tg.execute('ip route add <redacted-ip> via <redacted-ip> dev eth1.100')


    def removeVlanOnWanem(self, wanem_sess, vlan_id, wanem_vlan_int, wanem_vlan_ip, sp_vlan_ip):
        self.step.genStep("Remove static route on Wanem")
        wanem_sess.execute('route del %s gw %s %s.%s' % (sp_vlan_ip, wanem_vlan_ip, wanem_vlan_int, vlan_id))
        # tg.execute('ip route del <redacted-ip> via <redacted-ip> dev eth1.100')
        self.step.genStep("Remove vlan 100 for %s interface on TG" % wanem_vlan_int)
        wanem_sess.execute('sudo vconfig rem %s.%s' % (wanem_vlan_int, vlan_id))

    def add_sub_interface(self,spa, iface, ip, vlan=None, mask=None, wanNexthop=None, update_dep={}):
        '''

        :param spa:
        :param iface: interface name as a string eg. "lan0"
        :param ip:
        :param vlan: string value
        :param mask: integer value
        :param update_dep:{
        zone:
        label:
        fwmode:
        }
        :return:

        Enhancement : Added to pass mask as value in argument
        Enhancement Author: Anil Rao (19th April 2021)
        '''
        self.step.genStep("Add sub interface")
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                dep_ifaces["applianceIPs"].append(dep_ifaces["applianceIPs"][0].copy())
                logging.info("ip.............%s......%s"%(ip,dep_ifaces["applianceIPs"][-1]["ip"]))
                dep_ifaces["applianceIPs"][-1]["ip"] = ip
                if vlan:
                    dep_ifaces["applianceIPs"][-1]["vlan"] = vlan
                if mask is not None:
                    dep_ifaces["applianceIPs"][-1]["mask"] = mask
                if wanNexthop is not None:
                    dep_ifaces["applianceIPs"][-1]["wanNexthop"] = wanNexthop
                logging.info("Deployment data to post %s"%dep_data)
                appliancePostBySp(RestURL.DEPLOYMENT,dep_data, spa)
                logging.info("Added sub iface %s with ip %s" % (iface,ip))
                if update_dep:
                    update_dep['phy_interface'] = iface
                    self.update_deployment_profile(spa, sub_int_update=True,sub_interfaces=[update_dep])
                    logging.info("Updated Deploymentfor sub iface %s with ip %s" % (iface, ip))
                break
        else:
            logging.warning("Unable to find the interface %s"%iface)

    def del_sub_interface(self,spa, iface, ip, vlan=None):
        '''

        :param spa:
        :param iface:
        :param ip:
        :param vlan:
        :return:
        '''
        self.step.genInfo("Delete sub interface")
        if vlan:
            vlan = int(vlan)
        dep_data = applianceGetBySp(RestURL.DEPLOYMENT, spa)
        flag = False
        for dep_ifaces in dep_data["modeIfs"]:  # dep_data["modeIfs"] is a list of dict, lan0/lan1/wan0
            if iface == dep_ifaces["ifName"]:
                for sub_iface in dep_ifaces["applianceIPs"]:
                    if sub_iface['ip'] == ip and sub_iface.get("vlan") == vlan:
                        dep_ifaces["applianceIPs"].pop(dep_ifaces["applianceIPs"].index(sub_iface))
                        logging.info("Going to delete the iface %s subinterface %s ip and vlan %s" % (iface,ip, str(vlan)))
                        logging.info("Deployment data to post %s" % dep_data)
                        appliancePostBySp(RestURL.DEPLOYMENT, dep_data, spa)
                        flag = True
                        break
                else:
                    logging.warning("Unable to find the sub interface ip :%s and vlan %s" % (ip,str(vlan)))
        return flag

    def RemoveLanRoutesOnWanem(self, wanem_sess, lan_ips, gws):
        for index in range(len(lan_ips)):
            cmd = 'ip route del %s/32 via %s' %(lan_ips[index], gws[index])
            wanem_sess.execute(cmd)

    def updateMGMTServices(self, sp=None, add_label=False, **kwargs):
        ###
        # updateMGMTServices(applianceName, sshd="lan0", node="mgmt0")
        ###
        self.step.genStep('Configure source interface for management services.')
        if sp is None:
            sp=self.sp1
        applianceName = sp['name']
        mgmt_config = self.getMgmtServices(applianceName)
        nepk = self.getApplianceID(applianceName)
        for service, srcinterface in list(kwargs.items()):
            if service in ["netflowd", "node", "ntpd", "snmpd", "sshd", "syslogd"]:
                mgmt_config[service].update({"srcinf": srcinterface})
            else:
                assert_false(True, "management service not identified" )
        self.step.genInfo(mgmt_config)
        postGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk, mgmt_config)
        time.sleep(10)

    def getMgmtServices(self, applianceName):
        """
        Get Mgmt Services
        """
        nepk = self.getApplianceID(applianceName)
        results = getGmsRestSession(GmsRestURL.MGMT_SERVICES % nepk)
        return results


