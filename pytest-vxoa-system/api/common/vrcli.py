'''
Created on 12/16/2016

@author: jhuang
'''
from vrhelper import createVRSessions
import unittest_globals
import logging
import time
import re
import random
import ipaddress
import lab_credentials


def createAllVRInfo(user=None, password=None, ssh_private_key=None):
    """
    Get all VRs info and create the ssh sessions to VRs.
    Return:
        return a list with VRs information:
        [{'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'VR1-DC', 'vrsess': <session.VR_Shell object at 0x7f7f68c047d0>, 'role': 'vrcli', 'login': 'root', 'password': '<redacted>', 'id': 1372L},
         {'mgmt_addr': '<redacted-ip>', 'init_script': '', 'name': 'VR2-DC', 'vrsess': <session.VR_Shell object at 0x7f7f68c049d0>, 'role': 'vrcli', 'login': 'root', 'password': '<redacted>', 'id': 1373L}]

    """
    testbed = unittest_globals.UnitTestGlobals.getTestbed()
    vrs = testbed.VRs()
    vr_sess = createVRSessions(user=user, password=password, ssh_private_key=ssh_private_key)
    for vr_num, vr in enumerate(vrs):
        vr['vr_sess'] = vr_sess[vr_num]
    return vrs


def createSpecificVRInfo(vr_names = [], user=None, password=None, ssh_private_key=None):
    """
    Get specific VRs info and create the ssh sessions to VRs.
    Params:
        vr_names: VRs name list.
    Return:
        return a list with VRs information, same format as output of createAllVRInfo()
    Example:
        # VRs
        self.vr_names = ['VR1-DC','VR2-DC']
        self.vrs = createSpecificVRInfo(self.vr_names)
    """
    if len(vr_names) == 0:
        vrs = createAllVRInfo()
    else:
        testbed = unittest_globals.UnitTestGlobals.getTestbed()
        vrs = testbed.VRs()
        logging.info('Get specific VRs: %s' % vr_names)
        vrs_tmp = []
        for name in vr_names:
            for vr in vrs:
                if vr['name'].endswith(name):
                    vrs_tmp.append(vr)
                    break
        vrs = vrs_tmp
        #for vr in vrs:
        #    logging.info("%s: %s" % (vr['name'], vr))
        vr_sess = createVRSessions(vr_names, user=user, password=password, ssh_private_key=ssh_private_key)
        set_vr_timeout = ['conf t', 'line vty 0 15', 'exec-timeout 120', 'end', 'write']
        for vr_num, vr in enumerate(vrs):
            vr['vr_sess'] = vr_sess[vr_num]
            # logging.info('%s: %s' % (vr['name'], vr))
            list(map(lambda x: vr['vr_sess'].execute(x, timeout=120), set_vr_timeout))
    logging.info('vr_names: %s' % vr_names)
    logging.info('vrs: %s' % vrs)
    return vrs


def clearAllVRInfo(vrs):
    """
    Close the ssh sessions.
    """
    for vr in vrs:
        vr['vr_sess'].close()
        del vr['vr_sess']


def configVRBGP(vr_session, bgp_on_vr):
    """
    router bgp 1000
        bgp log-neighbor-changes
        redistribute static
        distribute-list 99 out
        neighbor <redacted-ip> remote-as 100
        neighbor <redacted-ip> password admin
    """
    # add access-list
    addACLToFilterOutCorporateNetworkSubnets(vr_session)
    # bgp
    vr_bgp_as = getVRBGPAS(vr_session)
    logging.info("Trying to config bgp on VR.")
    vr_session.execute("", timeout=120)
    vr_session.execute("conf t")
    vr_session.execute("no service password-encryption")
    if vr_bgp_as != bgp_on_vr[0]:
        vr_session.execute("no router bgp %s" % vr_bgp_as)
    else:
        vr_session.execute("no router bgp %s" % bgp_on_vr[0])
    #vr_session.execute("enable password %s" % bgp_on_vr[3])
    vr_session.execute("router bgp %s" % bgp_on_vr[0])
    vr_session.execute("no redistribute connected")
    vr_session.execute("neighbor %s remote-as %s" % (bgp_on_vr[1], bgp_on_vr[2]))
    if bgp_on_vr[3] != '':
        vr_session.execute("neighbor %s password %s" % (bgp_on_vr[1], bgp_on_vr[3]))
    # tunnel flap in 60 seconds
    vr_session.execute("neighbor %s timers 60 180" % bgp_on_vr[1])
    for i, item in enumerate(bgp_on_vr[-1]):
        vr_session.execute("redistribute %s" % item)
    vr_session.execute("bgp log-neighbor-changes")
    vr_session.execute("distribute-list 99 out")
    vr_session.execute("end")
    vr_session.execute("write mem")
    time.sleep(5)
    ret = getVRBGP(vr_session, bgp_on_vr[0], 'full')
    return ret


def configVRBGPEnhanced(vr_session, bgp_on_vr):
    """
    router bgp 300
        bgp default local-preference 100
        default-metric 70
        bgp log-neighbor-changes
        redistribute static
        neighbor <redacted-ip> remote-as 300
        neighbor <redacted-ip> password QTTyEyMl
        neighbor <redacted-ip> timer 20 60
        neighbor <redacted-ip> weight 65535
        neighbor <redacted-ip> send-community
        neighbor <redacted-ip> route-map HJR out
    route-map HJR permit 10
        match ip address 99
        set as-path prepend 301 401 501
        set community 1:301 2:401 3:501
        set local-preference 300
        set metric 20
        set tag 7971
        set weight 3000
    """
    # add access-list
    addACLToFilterOutCorporateNetworkSubnets(vr_session)
    # bgp
    vr_bgp_as = getVRBGPAS(vr_session)
    vr_session.execute("", timeout=120)
    vr_session.execute("conf t")
    vr_session.execute("no service password-encryption")
    vr_session.execute("ip bgp-community new-format")
    # route-map
    is_set_route_map = 'route-map' in bgp_on_vr
    if is_set_route_map:
        for rtm in bgp_on_vr['route-map']:
            vr_session.execute("no route-map %s permit 10" % rtm[0])
            vr_session.execute("route-map %s permit 10" % rtm[0])
            vr_session.execute("match ip address 99")
            if rtm[1]:
                vr_session.execute("set community %s" % rtm[1])
            if rtm[2]:
                vr_session.execute("set as-path prepend %s" % rtm[2])
            vr_session.execute("set local-preference %s" % rtm[3])
            vr_session.execute("set metric %s" % rtm[4])
            # "HJR" used as BGP outbound route-map, set tag/weight not supported
            #vr_session.execute("set tag %s" % rtm[5])
            #vr_session.execute("set weight %s" % rtm[6])
            vr_session.execute("exit")
    # router bgp
    if vr_bgp_as != bgp_on_vr['asn']:
        vr_session.execute("no router bgp %s" % vr_bgp_as)
    else:
        vr_session.execute("no router bgp %s" % bgp_on_vr['asn'])
    vr_session.execute("router bgp %s" % bgp_on_vr['asn'])
    vr_session.execute("bgp log-neighbor-changes")
    vr_session.execute("no redistribute connected")
    vr_session.execute("no distribute-list 99 out")
    if bgp_on_vr['local_pref'] != 0:
        vr_session.execute("bgp default local-preference %s" % bgp_on_vr['local_pref'])
    if bgp_on_vr['metric'] != 0:
        vr_session.execute("default-metric %s" % bgp_on_vr['metric'])
    for adv in bgp_on_vr['adv']:
        vr_session.execute("redistribute %s" % adv)
    for nbr in bgp_on_vr['neighbor']:
        vr_session.execute("neighbor %s remote-as %s" % (nbr[0], nbr[1]))
        vr_session.execute("neighbor %s send-community" % nbr[0])
        if nbr[2] != '':
            vr_session.execute("neighbor %s password %s" % (nbr[0], nbr[2]))
        vr_session.execute("neighbor %s timers %d %d" % (nbr[0], nbr[3], nbr[4]))
        if nbr[5] != 0:
            vr_session.execute("neighbor %s weight %d" % (nbr[0], nbr[5]))
        if is_set_route_map:
            vr_session.execute("neighbor %s route-map %s out" % (nbr[0], nbr[6]))
        else:
            vr_session.execute("neighbor %s distribute-list 99 out" % nbr[0])
    vr_session.execute("end")
    vr_session.execute("write mem")
    vr_session.execute("clear ip bgp *")
    time.sleep(5)
    ret = getVRBGP(vr_session, bgp_on_vr['asn'], 'full')
    return ret

def removeVRBGPOSPF(vr_session, rm_type='both'):
    if rm_type == 'bgp' or rm_type == 'both':
        logging.info('Remove exist BGP')
        vr_bgp_as = 0
        vr_bgp = vr_session.execute("sh run | include outer bgp", timeout=90)
        if vr_bgp:
            vr_bgp_as_c = re.findall(r'router bgp\s+(\d+)', vr_bgp, re.M)
            if len(vr_bgp_as_c) >= 1:
                vr_bgp_as = int(vr_bgp_as_c[0])
            logging.info('VR Running BGP AS: %s' % vr_bgp_as)
            vr_session.execute("conf t")
            vr_session.execute("no router bgp %s" % vr_bgp_as)
            vr_session.execute("exit")
    if rm_type == 'ospf' or rm_type == 'both':
        logging.info('Remove exist OSPF')
        vr_ospf_proccess_id = 1
        vr_ospf = vr_session.execute("sh run | include outer ospf", timeout=90)
        if vr_ospf:
            ret_ids = re.findall(r'router ospf\s+(\d+)', vr_ospf, re.M)
            if len(ret_ids) >= 1:
                vr_ospf_proccess_id = int(ret_ids[0])
            logging.info('VR Running OSPF Process ID: %s' % vr_ospf_proccess_id)
            vr_session.execute("conf t")
            vr_session.execute("no router ospf %s" % vr_ospf_proccess_id)
            vr_session.execute("exit")

def configVROSPF(vr_session, ospf_on_vr):
    """
    router ospf 1
        distribute-list 99 out
        router-id <redacted-ip>
        redistribute static metric 30 subnets tag 830
        network <redacted-ip> 255.255.255.0 area 10

    """
    vr_ospf_proccess_id = 1
    vr_ospf = vr_session.execute("sh run | include ospf", timeout=90)
    if vr_ospf:
        ret_ids = re.findall(r'router ospf\s+(\d+)', vr_ospf, re.M)
        if len(ret_ids) >= 1:
            vr_ospf_proccess_id = int(ret_ids[0])
        logging.info('VR Running OSPF Process ID: %s' % vr_ospf_proccess_id)

    logging.info("Trying to config OSPF on VR.")
    vr_session.execute("", timeout=120)
    vr_session.execute("conf t")
    vr_session.execute("no service password-encryption")
    vr_session.execute("no router ospf %s" % vr_ospf_proccess_id)
    vr_session.execute("no router ospf %s" % ospf_on_vr['process_id'])
    # route-map
    if 'route-map' in ospf_on_vr:
        for rtm in ospf_on_vr['route-map']:
            vr_session.execute("no route-map %s permit 10" % rtm[0])
            vr_session.execute("route-map %s permit 10" % rtm[0])
            vr_session.execute("match ip address 99")
            if rtm[1]:
                vr_session.execute("set community %s" % rtm[1])
            if rtm[2]:
                vr_session.execute("set as-path prepend %s" % rtm[2])
            vr_session.execute("set local-preference %s" % rtm[3])
            vr_session.execute("set metric %s" % rtm[4])
            vr_session.execute("exit")
    # Authentication goes under the specific interface
    for auth in ospf_on_vr['auth']:
        if auth[1] == 'None':
            vr_session.execute("interface %s" % auth[2])
            vr_session.execute("no ip ospf authentication")
            vr_session.execute("no ip ospf message-digest-key")
            vr_session.execute("exit")
        elif auth[1] == 'Text':
            vr_session.execute("interface %s" % auth[3])
            vr_session.execute("ip ospf authentication-key %s" % auth[2])
            vr_session.execute("exit")
        elif auth[1] == 'MD5':
            vr_session.execute("interface %s" % auth[4])
            vr_session.execute("ip ospf message-digest-key %s md5 %s" % (auth[2], auth[3]))
            vr_session.execute("exit")
    # Process ID
    vr_session.execute("router ospf %s" % ospf_on_vr['process_id'])
    # Router ID
    vr_session.execute("router-id %s" % ospf_on_vr['router_id'])
    # Redistribute
    if len(ospf_on_vr['redistribute']) > 0:
        for rdb in ospf_on_vr['redistribute']:
            if len(rdb) >= 4:
                vr_session.execute("redistribute %s route-map %s metric %s subnets tag %s" % (rdb[0], rdb[3], rdb[1], rdb[2]))
            elif len(rdb) == 3:
                vr_session.execute("redistribute %s metric %s subnets tag %s" % (rdb[0], rdb[1], rdb[2]))
            elif len(rdb) == 1:
                vr_session.execute("redistribute %s" % rdb[0])
    # Network
    if len(ospf_on_vr['network']) > 0:
        for ntk in ospf_on_vr['network']:
            vr_session.execute("network %s %s area %s" % (ntk[0], ntk[1], ntk[2]))
    # Authentication goes under 'router ospf <process-id>'
    for auth in ospf_on_vr['auth']:
        if auth[1] == 'Text':
            vr_session.execute("area %s authentication" % auth[0])
        elif auth[1] == 'MD5':
            vr_session.execute("area %s authentication message-digest" % auth[0])
    if 'nssa' in ospf_on_vr:
        for area in ospf_on_vr['nssa']:
            vr_session.execute("area %s nssa" % area[0])
    vr_session.execute("end")
    vr_session.execute("write mem")
    time.sleep(5)
    ret = vr_session.execute("sh run | section router ospf")
    logging.info(ret)
    return ret

def configVRRIP(vr_session, networks=[], version=1, redistribute=[]):
    """
    e.g redistribute=['static', 'connected', 'ospf 1']
    """
    logging.info('Config RIP')
    vr_session.execute("conf t")
    vr_session.execute('no router rip')
    vr_session.execute('router rip')
    for network in networks:
        vr_session.execute('network %s' % network)
    if version == 2:
        vr_session.execute('version %s' % version)
    for data in redistribute:
        vr_session.execute('redistribute %s' % data)
    vr_session.execute("end")
    vr_session.execute("write mem")
    time.sleep(5)
    ret = vr_session.execute("sh run | section router rip")
    logging.info(ret)
    return ret

def removeVRRIP(vr_session):
    logging.info('Remove existing RIP')
    vr_session.execute("conf t")
    vr_session.execute("no router rip")
    vr_session.execute("exit")

def getVRBGP(vr_session, vr_bgp_id, ret_format='simple'):
    if ret_format == 'full':
        vr_bgp = vr_session.execute("sh run | section router bgp %s" % vr_bgp_id, timeout=90)
    else:
        vr_bgp = vr_session.execute("sh run | include bgp %s" % vr_bgp_id, timeout=90)
    # logging.info("\r\n" + vr_bgp)
    return vr_bgp


def getVRBGPAS(vr_session):
    vr_bgp = getVRBGP(vr_session, '')
    vr_bgp_as = 0
    if vr_bgp:
        vr_bgp_as_c = re.findall(r'router bgp\s+(\d+)', vr_bgp, re.M)
        if len(vr_bgp_as_c) >= 1:
            vr_bgp_as = int(vr_bgp_as_c[0])
    logging.info('VR Running BGP AS: %s' % vr_bgp_as)
    return vr_bgp_as


def getVRSpecifyRoute(vr_session, specify_ip_routes, bestpath=0):
    """
    VR10-Site3#sh ip bgp <redacted-ip>/24
    BGP routing table entry for <redacted-ip>/24, version 15
    Paths: (2 available, best #2, table default)
      Not advertised to any peer
      Refresh Epoch 1
      Local
        <redacted-ip> from <redacted-ip> (<redacted-ip>)
          Origin IGP, metric 50, localpref 120, valid, internal
          Community: 19660900
          rx pathid: 0, tx pathid: 0
      Refresh Epoch 1
      Local
        <redacted-ip> from <redacted-ip> (<redacted-ip>)
          Origin IGP, metric 50, localpref 130, valid, internal, best
          Community: 19660900
          rx pathid: 0, tx pathid: 0x0

    :param vr_session:
    :param specify_ip_routes: <redacted-ip>/24
    :return:
    """
    if bestpath == 1:
        cmd = "sh ip bgp %s bestpath | tee /append -" % specify_ip_routes
    else:
        cmd = "sh ip bgp %s | tee /append -" % specify_ip_routes
    vr_bgp_specify_route = ''
    for num in range(1, 10):
        logging.info("Loop: %d/10, CLI: %s" % (num, cmd))
        output = vr_session.execute(cmd)
        network_not_in_table = output.strip().count('Network not in table')
        refresh_epoch = output.strip().count('Refresh Epoch')
        network_inaccessible = output.strip().count('inaccessible')
        # check if exist for valid data
        if network_not_in_table == 0 and refresh_epoch >= 1:
            if bestpath == 0 or (bestpath == 1 and network_inaccessible == 0):
                logging.info(output)
                vr_bgp_specify_route = output
                break
        else:
            time.sleep(15)
    return vr_bgp_specify_route


def getVRRoutesLearnedFromNeighbor(vr_session, nbr_ip, loops=8, interval=15):
    """
    VR10-Site3#sh ip bgp neighbors <redacted-ip> routes | tee /append -
    BGP table version is 1073, local router ID is <redacted-ip>
    Status codes: s suppressed, d damped, h history, * valid, > best, i - internal,
                  r RIB-failure, S Stale, m multipath, b backup-path, f RT-Filter,
                  x best-external, a additional-path, c RIB-compressed,
    Origin codes: i - IGP, e - EGP, ? - incomplete
    RPKI validation codes: V valid, I invalid, N Not found

         Network          Next Hop            Metric LocPrf Weight Path
     * i <redacted-ip>/24    <redacted-ip>             0    120      0 301 ?
     * i <redacted-ip>/24    <redacted-ip>             50    120      0 i
     * i <redacted-ip>/24    <redacted-ip>             0    120      0 301 ?
     * i <redacted-ip>/24    <redacted-ip>             0    120      0 301 ?
     * i <redacted-ip>/24    <redacted-ip>             50    120      0 i
     * i <redacted-ip>/32   <redacted-ip>            70    120      0 301 ?
    :param vr_session: vr_session
    :param nbr_ip: <redacted-ip>
    :return:
    """
    cmd = "sh ip bgp neighbors %s routes | tee /append -" % nbr_ip
    logging.info('Loop %d times to get routes' % loops)
    logging.info('CMD: %s' % cmd)
    output = ''
    tmp_len = 0
    for num in range(0, loops):
        ret = vr_session.execute(cmd)
        ret_len = len(ret)
        logging.info("Loop: %d/%d, ret size: %d" % (num + 1, loops, ret_len))
        if ret_len >= tmp_len:
            output = ret
            tmp_len = ret_len
        # no need to loop
        if num >= loops / 2 and ret_len <= tmp_len:
            break
        # sleep interval seconds and try again
        if num < loops - 1:
            logging.info("Sleep %d seconds and try again" % interval)
            time.sleep(interval)
    logging.info("getVRRoutesLearnedFromNeighbor:\r\n\r\n" + output)
    return output


def getVRRoutesAdvertisedToNeighbor(vr_session, nbr_ip, loops=4, interval=15):
    """
    sqabgp3-VR12#sh ip bgp neighbors <redacted-ip> advertised-routes | tee /append -
    BGP table version is 15, local router ID is <redacted-ip>
    Status codes: s suppressed, d damped, h history, * valid, > best, i - internal,
                  r RIB-failure, S Stale, m multipath, b backup-path, f RT-Filter,
                  x best-external, a additional-path, c RIB-compressed,
    Origin codes: i - IGP, e - EGP, ? - incomplete
    RPKI validation codes: V valid, I invalid, N Not found

         Network          Next Hop            Metric LocPrf Weight Path
     *>  <redacted-ip>/24   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/24   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/24   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/24   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/24   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/32   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/32   <redacted-ip>             70         32768 ?
     *>  <redacted-ip>/32  <redacted-ip>             70         32768 ?

    Total number of prefixes 8
    :param vr_session: vr_session
    :param nbr_ip: <redacted-ip>
    :return: ['<redacted-ip>/24', '<redacted-ip>/24', ..., '<redacted-ip>/32']
    """
    cmd = "sh ip bgp neighbors %s advertised-routes | tee /append -" % nbr_ip
    logging.info('Loop %d times to get the routes advertised to a BGP neighbor' % loops)
    logging.info('CMD: %s' % cmd)
    output = ''
    tmp_len = 0
    for num in range(0, loops):
        ret = vr_session.execute(cmd)
        ret_len = len(ret)
        logging.info("Loop: %d/%d, ret size: %d" % (num + 1, loops, ret_len))
        if ret_len >= tmp_len:
            output = ret
            tmp_len = ret_len
        # no need to loop
        if num >= loops / 2 and ret_len <= tmp_len:
            logging.info("Display the routes advertised to a BGP neighbor:\r\n\r\n" + output)
            break
        # sleep interval seconds and try again
        if num < loops - 1:
            logging.info("Sleep %d seconds and try again" % interval)
            time.sleep(interval)
    vr_adv_routes = []
    if 'No such neighbor or address family' not in output:
        rows = output.split('\r\n')
        for i, adv_line in enumerate(rows):
            if adv_line.strip().startswith('*>'):
                adv_route = adv_line.strip().split()[1]
                vr_adv_routes.append(adv_route)
    logging.info('BGP neighbor: %s, adv_routes: %s' % (nbr_ip, vr_adv_routes))
    return vr_adv_routes


def verifySPAdvLocalPref(vr_session, nbr_ip, local_pref=100):
    exp_local_pref = 100 if local_pref==0 else local_pref
    limited_to_peer = True
    output = getVRRoutesLearnedFromNeighbor(vr_session, nbr_ip)
    if output:
        rows = output.split('\r\n')
        for i, row in enumerate(rows):
            if row.startswith('*'):
                if int(row.split()[5]) != exp_local_pref:
                    limited_to_peer = False
    logging.info('Nbr: %s, exp_local_pref: %s, Limited to peer: %s' % (nbr_ip, exp_local_pref, limited_to_peer))
    return limited_to_peer


def getCorporateNetworkGateWay(vr_session):
    rt_gw = vr_session.execute("sh run | i ip route 10.0.194.")
    rt_rs = rt_gw.split("\r\n")
    if len(rt_rs) == 0:
        rt_gw = vr_session.execute("sh run | i ip route 172.30.1.")
        rt_rs = rt_gw.split("\r\n")
    cn_gw = rt_rs[0].split()[-1]
    logging.info("Get corporate network gateway: %s" % cn_gw)
    return cn_gw


def addACLToFilterOutCorporateNetworkSubnets(vr_session, cn_gw=''):
    logging.info("Add ACL Start: %s" % time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
    ret99 = vr_session.execute("sh access-list 99", timeout=90)
    # logging.info("access-list 99: \r\n" + ret99)
    if len(str(ret99).strip()) == 0:
        vr_session.execute("conf t")
        vr_session.execute("no access-list 99", timeout=60)
        vr_session.execute("end")
        vr_session.execute("write")
        if cn_gw == '':
            cn_gw = getCorporateNetworkGateWay(vr_session)
        ret_out = vr_session.execute("sh run | include %s" % cn_gw, timeout=60)
        # logging.info("\r\n" + ret_out)
        """
        autop-rtrA# sh run | include ip route  
        ip route <redacted-ip> 255.255.255.255 <redacted-ip>
        ip route <redacted-ip> 255.255.255.255 <redacted-ip>
        ip route <redacted-ip> 255.255.255.255 <redacted-ip>
        ip route <redacted-ip> 255.255.255.255 <redacted-ip> 
        ip route <redacted-ip> 255.255.255.0 <redacted-ip>
        ip route <redacted-ip> 255.255.255.0 <redacted-ip>
        """
        # Add Corporate Network GateWay on virtual router to make sure reachable for ssh session;
        # Add acl filter to deny all corporate network routes to not redistribute;
        cfg_cn_routes = [
            # fc17c
            (lab_credentials.get('ip_0511')),
            (lab_credentials.get('ip_0508')),
            # fc17d
            (lab_credentials.get('ip_0533')),
            (lab_credentials.get('ip_0530')),
            # fc17e and fc17f
            (lab_credentials.get('ip_2124')),
            (lab_credentials.get('ip_2127')),
            (lab_credentials.get('ip_2134')),
            (lab_credentials.get('ip_2141')),
            (lab_credentials.get('ip_0563')),
            (lab_credentials.get('ip_0558')),
            # sslvpn
            (lab_credentials.get('ip_2917')),
            # vpnhq1 and vpnhq2
            (lab_credentials.get('ip_2918')),
            # SilvePeak GuangZhou
            (lab_credentials.get('ip_2939')),
            # cn_gw: <redacted-ip>
            cn_gw.rsplit('.', 1)[0] + '.0/24'
        ]
        logging.info("cfg_cn_routes: %s" % cfg_cn_routes)
        ret_rows = ret_out.split("\r\n")
        subnet_rm = []
        for num, rs in enumerate(ret_rows):
            if cn_gw != '' and rs.strip().endswith(cn_gw):
                # ['ip', 'route', '<redacted-ip>', '255.255.255.255', '<redacted-ip>']
                cn_ip = rs.strip().split()[2]
                # '<redacted-ip>'
                if cn_ip not in cfg_cn_routes:
                    # remove those useless ip routes
                    subnet_rm.append(rs.strip())
        logging.info("Add access-list 99 to deny all corporate network subnets to not redistribute")
        vr_session.execute("conf t", timeout=90)
        for ip_route in subnet_rm:
            vr_session.execute("no %s" % ip_route, timeout=60)
            time.sleep(1)
        for cn_route in cfg_cn_routes:
            ip_num = cn_route.split('.')
            if ip_num[0] == '0' and ip_num[1] == '0' and ip_num[2] == '0' and ip_num[3] == '0':
                cn_mask = ('0.0.0.0')
            elif ip_num[0] != '0' and ip_num[1] == '0' and ip_num[2] == '0' and ip_num[3] == '0':
                cn_mask = ('255.0.0.0')
            elif ip_num[0] != '0' and ip_num[1] != '0' and ip_num[2] == '0' and ip_num[3] == '0':
                cn_mask = ('255.255.0.0')
            elif ip_num[0] != '0' and ip_num[1] != '0' and ip_num[2] != '0' and ip_num[3] == '0':
                cn_mask = ('255.255.255.0')
            else:
                cn_mask = ('255.255.255.255')
            vr_session.execute("ip route %s %s %s" % (cn_route, cn_mask, cn_gw), timeout=60)
        for cn_route in cfg_cn_routes:
            vr_session.execute("access-list 99 deny %s" % cn_route, timeout=60)
        vr_session.execute("access-list 99 permit any", timeout=60)
        vr_session.execute("end", timeout=60)
        vr_session.execute("write", timeout=60)
        time.sleep(5)
        ret99 = vr_session.execute("sh access-list 99 | tee /append -", timeout=90)
        logging.info("\r\n" + ret99)
    logging.info("Add ACL end: %s" % time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()))
    return ret99


def configVRRoutes(vr_session, ip_addr, next_hop='', do_remove='add', tag=''):
    """
    according to the given ip_addr to set a static ip route:
    /32: ip route <redacted-ip> 255.255.255.255 <redacted-ip>
    /24: ip route <redacted-ip> 255.255.255.0 <redacted-ip>
    /16: ip route <redacted-ip> 255.255.0.0 <redacted-ip>
     /8: ip route <redacted-ip> 255.0.0.0 <redacted-ip>
     /0: ip route 0.0.0.0 0.0.0.0 <redacted-ip>
    """
    ip_num = ip_addr.split('.')
    if ip_num[0] == '0' and ip_num[1] == '0' and ip_num[2] == '0' and ip_num[3] == '0':
        ip_mask = ('0.0.0.0')
    elif ip_num[0] != '0' and ip_num[1] == '0' and ip_num[2] == '0' and ip_num[3] == '0':
        ip_mask = ('255.0.0.0')
    elif ip_num[0] != '0' and ip_num[1] != '0' and ip_num[2] == '0' and ip_num[3] == '0':
        ip_mask = ('255.255.0.0')
    elif ip_num[0] != '0' and ip_num[1] != '0' and ip_num[2] != '0' and ip_num[3] == '0':
        ip_mask = ('255.255.255.0')
    else:
        ip_mask = ('255.255.255.255')
    vr_session.execute("", timeout=120)
    vr_session.execute("conf t")
    vr_session.execute("no ip route %s %s" % (ip_addr, ip_mask))
    vr_session.execute("end")
    vr_session.execute("write")
    time.sleep(5)
    if do_remove == 'add':
        if next_hop == '':
            ret_output = vr_session.execute(("sh run | i ip route " + lab_credentials.get('ip_0511')))
            ret_rows = ret_output.split("\r\n")
            next_hop = ret_rows[0].split()[-1] if len(ret_rows) > 0 else (lab_credentials.get('ip_0511'))
        if tag:
            static_ip_route = "ip route %s %s %s tag %s" % (ip_addr, ip_mask, next_hop, tag)
        else:
            static_ip_route = "ip route %s %s %s" % (ip_addr, ip_mask, next_hop)
        logging.info("Trying to add a static route on VR: %s" % static_ip_route)
        vr_session.execute("conf t")
        vr_session.execute("%s" % static_ip_route)
        vr_session.execute("end")
        vr_session.execute("write")
        time.sleep(5)
    ret = vr_session.execute("sh run | include ip route %s" % ip_addr)
    logging.info(ret)


def enableDisableVRInterface(vr_session, state='enable', interface=2):
    logging.info("%s interface GigabitEthernet %s" % (state.capitalize(), interface))
    ret1 = vr_session.execute("sh run int g2")
    logging.info(ret1)
    vr_session.execute("conf t")
    vr_session.execute("int g%s" % interface)
    vr_session.execute("shut" if state == 'disable' else "no shut")
    vr_session.execute("end")
    ret2 = vr_session.execute("sh run int g2")
    logging.info(ret2)


def waitUntilExpectedRouteExistOnVR(vr_session, exp_route='', loops=8, interval=15):
    """
    VR11-Site4#sh ip route | in <redacted-ip>
    B        <redacted-ip> [20/50] via <redacted-ip>, 00:00:04
    """
    logging.info('Wait until VR exist expected route: %s' % exp_route)
    for num in range(1, loops):
        ret = vr_session.execute('sh ip route | in %s' % exp_route)
        xt_cnt = ret.count(str(exp_route))
        logging.info("ret.count(%s): %s" %  (exp_route, xt_cnt))
        # no need to continue to loop if found exp_route
        if xt_cnt >= 1:
            logging.info(ret)
            break
        # sleep interval seconds and try again
        if num < loops:
            logging.info("Sleep %s seconds and try again" % interval)
            time.sleep(interval)


def getVRRoutes(vr_session, exp_route='', loops=8, interval=15):
    """
    VR3-DC#sh ip route | tee /append -
    Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
           D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
           N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
           E1 - OSPF external type 1, E2 - OSPF external type 2
           i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
           ia - IS-IS inter area, * - candidate default, U - per-user static route
           o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
           a - application route
           + - replicated route, % - next hop override

    Gateway of last resort is not set

          <redacted-ip>/8 is variably subnetted, 26 subnets, 3 masks
    S        <redacted-ip>/32 [1/0] via <redacted-ip>
    C        <redacted-ip>/25 is directly connected, GigabitEthernet4
    L        <redacted-ip>/32 is directly connected, GigabitEthernet4
    C        <redacted-ip>/24 is directly connected, GigabitEthernet3
    L        <redacted-ip>/32 is directly connected, GigabitEthernet3
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    C        <redacted-ip>/24 is directly connected, GigabitEthernet1
    L        <redacted-ip>/32 is directly connected, GigabitEthernet1
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    C        <redacted-ip>/24 is directly connected, GigabitEthernet2
    L        <redacted-ip>/32 is directly connected, GigabitEthernet2
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    S        <redacted-ip>/24 [1/0] via <redacted-ip>
    C        <redacted-ip>/24 is directly connected, Loopback0
    L        <redacted-ip>/32 is directly connected, Loopback0
    S        <redacted-ip>/24 [1/0] via <redacted-ip>
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
    B     <redacted-ip>/24 [20/60] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/0] via <redacted-ip>, 00:04:49
          <redacted-ip>/32 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 00:04:49
          <redacted-ip>/32 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 00:04:49

    :param vr_session: VR session
    :param exp_route: Expected route exist in route
    :return:
        vr_routes: {
            'connected': [],
            'static': [],
            'bgp': []
        }
    """
    vr_routes = {
        'connected': [],
        'static': [],
        'bgp': [],
        'ospf': []
    }
    logging.info('Loop to get VR ip routes')
    ret_tmp = []
    len_tmp = 0
    if exp_route:
        waitUntilExpectedRouteExistOnVR(vr_session, exp_route)
        loops = 4
    for num in range(1, loops):
        ret = vr_session.execute("sh ip route | tee /append -")
        ret_len = len(ret)
        logging.info("Loop: %d/%s, ret size: %d" % (num, loops, ret_len))
        rows = ret.split('\r\n')
        # consider exist subnet only if ret more than 12 rows
        if len(rows) >= 12 and len_tmp < ret_len:
            ret_tmp = rows[12:]
            len_tmp = ret_len
        # no need to continue to loop if found exp_route
        if (num >= loops/2 and ret_len <= len_tmp):
            break
        # sleep interval seconds and try again
        if num < loops-1:
            logging.info("Sleep %d seconds and try again" % interval)
            time.sleep(interval)
    # remove those prefix empty spaces with strip
    rows = [x.strip() for x in ret_tmp]
    # classify vr routes according to the first letter
    for i, row in enumerate(rows):
        if row.startswith('L ') or row.startswith('C '):
            subnet = getSubnetWithMask(i, row, rows)
            vr_routes['connected'].append(subnet)
        elif row.startswith('S '):
            subnet = getSubnetWithMask(i, row, rows)
            vr_routes['static'].append(subnet)
        elif row.startswith('B '):
            subnet = getSubnetWithMask(i, row, rows)
            vr_routes['bgp'].append(subnet)
        elif row.startswith('O '):
            subnet = getSubnetWithMask(i, row, rows)
            vr_routes['ospf'].append(subnet)
    logging.info('VR routes: %s' % vr_routes)
    return vr_routes


def getVRRoutesDict(vr_session):
    """
    VR3-DC#sh ip route | tee /append -
    Codes: L - local, C - connected, S - static, R - RIP, M - mobile, B - BGP
           D - EIGRP, EX - EIGRP external, O - OSPF, IA - OSPF inter area
           N1 - OSPF NSSA external type 1, N2 - OSPF NSSA external type 2
           E1 - OSPF external type 1, E2 - OSPF external type 2
           i - IS-IS, su - IS-IS summary, L1 - IS-IS level-1, L2 - IS-IS level-2
           ia - IS-IS inter area, * - candidate default, U - per-user static route
           o - ODR, P - periodic downloaded static route, H - NHRP, l - LISP
           a - application route
           + - replicated route, % - next hop override

    Gateway of last resort is not set

          <redacted-ip>/8 is variably subnetted, 26 subnets, 3 masks
    S        <redacted-ip>/32 [1/0] via <redacted-ip>
    C        <redacted-ip>/25 is directly connected, GigabitEthernet4
    L        <redacted-ip>/32 is directly connected, GigabitEthernet4
    C        <redacted-ip>/24 is directly connected, GigabitEthernet3
    L        <redacted-ip>/32 is directly connected, GigabitEthernet3
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    C        <redacted-ip>/24 is directly connected, GigabitEthernet1
    L        <redacted-ip>/32 is directly connected, GigabitEthernet1
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    C        <redacted-ip>/24 is directly connected, GigabitEthernet2
    L        <redacted-ip>/32 is directly connected, GigabitEthernet2
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/50] via <redacted-ip>, 13:49:39
    S        <redacted-ip>/24 [1/0] via <redacted-ip>
    C        <redacted-ip>/24 is directly connected, Loopback0
    L        <redacted-ip>/32 is directly connected, Loopback0
    S        <redacted-ip>/24 [1/0] via <redacted-ip>
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
          <redacted-ip>/24 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 13:49:39
    B     <redacted-ip>/24 [20/60] via <redacted-ip>, 13:49:39
    B        <redacted-ip>/24 [20/0] via <redacted-ip>, 00:04:49
          <redacted-ip>/32 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 00:04:49
          <redacted-ip>/32 is subnetted, 1 subnets
    B        <redacted-ip> [20/50] via <redacted-ip>, 00:04:49

    :param vr_session: VR session
    :return:
        vr_routes: {
            'connected': {},
            'static': {},
            'bgp': {}
        }
    """
    vr_routes = {
        'connected': {},
        'static': {},
        'bgp': {},
        'ospf': {}
    }
    ret = vr_session.execute("sh ip route | tee /append -")
    rows = ret.split('\r\n')
    for row in rows:
        if row.endswith(' subnets'):
            continue
        if row.startswith('L '):
            pass
        if row.startswith('O E'):
            metr_type, subnet = re.match(r'O (E\d+)\s+([0-9./]+)', row).groups()
            vr_routes['ospf'].update({subnet:{'metric_type':metr_type}})
    logging.info('VR routes: %s' % vr_routes)
    return vr_routes


def getSubnetWithMask(i, row, rows):
    # For L - local, C - connected, S - static, B - BGP:
    # rows[i-1] = '      <redacted-ip>/24 is subnetted, 1 subnets'
    # row = 'S        <redacted-ip> [1/0] via <redacted-ip>'
    # return subnet = '<redacted-ip>/24'

    # For O - OSPF:
    # rows[i-1] = '      <redacted-ip>/24 is subnetted, 1 subnets
    # row = "O E2     <redacted-ip> [110/71] via <redacted-ip>, 00:00:04, GigabitEthernet2"
    # return subnet = '<redacted-ip>/24'

    # subnet = '<redacted-ip>'
    subnet_tmp = [_f for _f in row.strip().split() if _f]
    if subnet_tmp[0] == 'O':
        subnet = subnet_tmp[2] if subnet_tmp[1].startswith('E') else subnet_tmp[1]
    else:
        subnet = subnet_tmp[1]
    if '/' not in subnet:
        # sn = '<redacted-ip>/24'
        # backward to find the share network for case like below:
        """
                      <redacted-ip>/32 is subnetted, 2 subnets
        S        <redacted-ip> [1/0] via <redacted-ip>
        B        <redacted-ip> [20/70] via <redacted-ip>, 00:00:10
        """
        subs = subnet.split('.')
        mask = '/24'
        for num in range(0, i):
            # find the previous row startswith 172
            previous_row = rows[i-1-num].strip()
            # <redacted-ip>/32 is subnetted, 2 subnets
            if previous_row.startswith(subs[0]):
                # sn = '<redacted-ip>/32'
                sn = [_f for _f in previous_row.split() if _f][0]
                # mask = '/32'
                mask = sn[sn.index('/'):]
                break
        # subnet = '<redacted-ip>/32'
        subnet += mask
    return subnet


def configVRPPPoE(vr_session, pppoe_config, pppoe_auth='', pppoe_ac='', int_flap=''):
    """
    conf t
    no service password-encryption
    username jhuang password 0 <redacted>
    bba-group pppoe global
        virtual-template 1
        ac name ac1
        exit
    interface gigabitethernet2
        negotiation auto
        no shutdown
        pppoe enable group bba1
        exit
    interface virtual-template 1
        description pppoe bba1
        mtu 1492
        ip unnumbered GigabitEthernet 2
        peer default ip address pool pppoepool1
        ppp authentication chap pap
        exit
    ip local pool pppoepool1 <redacted-ip> <redacted-ip>
    end
    write mem
    """
    x = random.sample(list(range(1, 20)), 1) # get one random int from 1 to 20
    ip_from = str(ipaddress.ip_address(str(pppoe_config[6])) + x[0])
    ip_to = str(ipaddress.ip_address(str(pppoe_config[6])) + x[0] + 20)
    vr_session.execute("", timeout=120)
    vr_session.execute("conf t")
    vr_session.execute("no service password-encryption")
    #vr_session.execute("enable password %s" % pppoe_config[1])
    vr_session.execute("username %s password 0 %s" % (pppoe_config[0], pppoe_config[1]))
    vr_session.execute("no bba-group pppoe %s" % pppoe_config[2])
    vr_session.execute("bba-group pppoe %s" % pppoe_config[2])
    vr_session.execute("    virtual-template %s" % pppoe_config[3])
    if pppoe_ac:
        vr_session.execute("    ac name %s" % pppoe_ac)
    vr_session.execute("    exit")
    vr_session.execute("interface GigabitEthernet %s" % pppoe_config[4])
    vr_session.execute("    negotiation auto")
    if int_flap == 'shutdown':
        vr_session.execute("    shutdown")
    else:
        vr_session.execute("    no shutdown")
    vr_session.execute("    pppoe enable group %s" % pppoe_config[2])
    vr_session.execute("    exit")
    vr_session.execute("no interface virtual-template %s" % pppoe_config[3])
    vr_session.execute("interface virtual-template %s" % pppoe_config[3])
    vr_session.execute("    description pppoe %s" % pppoe_config[2])
    vr_session.execute("    mtu 1492")
    vr_session.execute("    ip unnumbered gigabitEthernet %s" % pppoe_config[4])
    vr_session.execute("    peer default ip address pool %s" % pppoe_config[5])
    vr_session.execute("    encapsulation ppp")
    if pppoe_auth == '':
        pppoe_auth = 'chap pap'
    vr_session.execute("    ppp authentication %s" % pppoe_auth)
    if pppoe_auth == 'eap':
        vr_session.execute("    ppp eap password 0 %s" % pppoe_config[1])
        vr_session.execute("    ppp eap local")
    vr_session.execute("    exit")
    vr_session.execute("no ip local pool %s" % pppoe_config[5])
    vr_session.execute("ip local pool %s %s %s" % (pppoe_config[5], ip_from, ip_to))
    vr_session.execute("end")
    vr_session.execute("write mem")
    vr_session.execute("", timeout=120)
    time.sleep(5)
    ret = vr_session.execute("sh ip local pool")
    logging.info('ip local pool: %s' % ret)


def getVRASPath(vr_session, nbr_ip, loops=6, interval=15):
    """
    VR10-Site3#sh ip bgp neighbors <redacted-ip> paths
    Address    Refcount Metric Path
    0x7F3E6376C580        7      0 300 300 300 ?
    0x7F3E6376C690        6     50 300 300 300 i
    """
    # wait a few seconds just to make sure the paths info is ready
    time.sleep(interval)
    cmd = "sh ip bgp neighbors %s paths | tee /append -" % nbr_ip
    output = vr_session.execute(cmd)
    logging.info(cmd + "\r\n\r\n" + output)
    # output = ''
    # logging.info('Loop %d times to get paths' % loops)
    # tmp_len = 0
    # for num in range(0, loops):
    #     logging.info("Loop: %d/%s, cmd: %s" % (num + 1, loops, cmd))
    #     ret = vr_session.execute(cmd)
    #     ret_len = len(ret)
    #     logging.info("ret size: %d" % ret_len)
    #     if ret_len > tmp_len:
    #         output = ret
    #         tmp_len = ret_len
    #     if num < loops - 1:
    #         logging.info("Sleep %d seconds and try again" % interval)
    #         time.sleep(interval)
    #     # no need to loop
    #     if num >= loops / 2 and ret_len <= tmp_len:
    #         break
    # logging.info(cmd + "\r\n\r\n" + output)
    return output


def verifyASPrependCount(vr_session, nbr_ip, asn, as_prepend_count=0, bgp_type='eBGP'):
    logging.info('Neighbor: %s, ASN: %s, AS Prepend Count: %s, BGP: %s' % (nbr_ip, asn, as_prepend_count, bgp_type))
    output = getVRASPath(vr_session, nbr_ip)
    logging.info("output: %s" % output)
    rows = output.split("\r\n")
    asn_appended_as_expected = False
    logging.info("By default, iBGP will no ASN appended, eBGP will have one ASN appended.")
    if bgp_type == 'iBGP':
        exp_as_path = 0
    else:
        exp_as_path = as_prepend_count + 1
    for num, row in enumerate(rows):
        row_str = row.strip()
        if row_str.endswith("?") or row_str.endswith("i"):
            act_as_path = row[31:].count(str(asn))
            logging.info("act_as_path: %s, exp_as_path: %s" % (act_as_path, exp_as_path))
            if act_as_path == exp_as_path:
                asn_appended_as_expected = True
            break
    return asn_appended_as_expected


def verifyRouteAppendedWithASN(vr_session, nbr_ip, asn, as_prepend_count=0, bgp_type='eBGP', exp_route=''):
    """
    VR10-Site3#sh ip bgp neighbors <redacted-ip> routes | tee /append -
    BGP table version is 43, local router ID is <redacted-ip>
    Status codes: s suppressed, d damped, h history, * valid, > best, i - internal,
                  r RIB-failure, S Stale, m multipath, b backup-path, f RT-Filter,
                  x best-external, a additional-path, c RIB-compressed,
    Origin codes: i - IGP, e - EGP, ? - incomplete
    RPKI validation codes: V valid, I invalid, N Not found

         Network          Next Hop            Metric LocPrf Weight Path
     *   <redacted-ip>/25    <redacted-ip>                            0 300 300 300 300 301 ?
     *   <redacted-ip>/24    <redacted-ip>             50             0 300 300 300 300 i
     *>  <redacted-ip>/24    <redacted-ip>                            0 300 300 300 300 301 ?
     *>  <redacted-ip>/24    <redacted-ip>             50             0 300 300 300 300 i
     *>  <redacted-ip>/24    <redacted-ip>                            0 300 300 300 300 301 ?
     *   <redacted-ip>/24    <redacted-ip>             50             0 300 300 300 300 i
     *   <redacted-ip>/24    <redacted-ip>             50             0 300 300 300 300 i
     *>  <redacted-ip>/24    <redacted-ip>                            0 300 300 300 300 301 ?
     *>  <redacted-ip>/24    <redacted-ip>             50             0 300 300 300 300 i
     *>  <redacted-ip>/32   <redacted-ip>                            0 300 300 300 300 301 ?
     *>  <redacted-ip>/32
                           <redacted-ip>             50             0 300 300 300 300 i
    Total number of prefixes 11
    :param vr_session: vr10
    :param nbr_ip: <redacted-ip>
    :param asn: 300
    :param as_prepend_count: 4
    :param bgp_type: 'iBGP' for iBGP or 'eBGP' for eBGP
    :param exp_route: <redacted-ip>/32
    :return: True
    """
    if exp_route != '':
        output = vr_session.execute('sh ip bgp %s subnets | tee /append -' % exp_route)
    else:
        output = getVRRoutesLearnedFromNeighbor(vr_session, nbr_ip)
    route_appended_asn = True
    logging.info("By default, iBGP will no ASN appended, eBGP will have one ASN appended.")
    if bgp_type == 'iBGP':
        asn_appended_exp = 0
    else:
        asn_appended_exp = as_prepend_count + 1
    logging.info('Neighbor: %s, ASN: %s, AS Prepend Count: %s, BGP: %s' % (nbr_ip, asn, as_prepend_count, bgp_type))
    if output:
        rows = output.split('\r\n')
        for num, row in enumerate(rows):
            #logging.info('Row(%d): %s' % (num, row))
            if row.endswith('?') or row.endswith('i'):
                asn_appended_act = row[62:].count(str(asn))
                if asn_appended_act != asn_appended_exp:
                    logging.info('Unmatched Row: %s' % row)
                    logging.info('asn_appended_act: %s, asn_appended_exp: %s' % (asn_appended_act, asn_appended_exp))
                    route_appended_asn = False
                    break
    logging.info('ASN Appended: %s' % route_appended_asn)
    return route_appended_asn


def getMEDAdvertisedToNeighbor(vr_session, nbr_next_hop):
    output = getVRRoutesLearnedFromNeighbor(vr_session, nbr_next_hop)
    act_med = 0
    if output:
        rows = output.split('\r\n')
        for num, row in enumerate(rows):
            if row.endswith('?') or row.endswith('i'):
                act_med = int(row[37:].split()[0])
                break
    logging.info('NBR NEXT-HOP: %s, act_med: %d' % (nbr_next_hop, act_med))
    return act_med


def getVRTimers(vr_session, nbr_next_hop):
    """
    VR9-Site3#sh ip bgp neighbors <redacted-ip> | include keepalive interval
    Last read 00:00:15, last write 00:00:06, hold time is 54, keepalive interval is 18 seconds
    Configured hold time is 60, keepalive interval is 20 seconds
    """
    nbr_timer = {
        'nbr': nbr_next_hop,
        'act': {
            'ka': 0,
            'ht': 0
        },
        'cfg': {
            'ka': 0,
            'ht': 0
        }
    }
    cmd1 = "sh run | include neighbor %s timers" % nbr_next_hop
    ret1 = vr_session.execute(cmd1)
    logging.info(cmd1 + "\r\n\r\n" + ret1)
    nbr_timer['cfg']['ka'] = int(ret1.split()[-2])
    nbr_timer['cfg']['ht'] = int(ret1.split()[-1])
    cmd2 = "sh ip bgp neighbors %s | include keepalive interval" % nbr_next_hop
    ret2 = vr_session.execute(cmd2)
    logging.info(cmd2 + "\r\n\r\n" + ret2)
    nbr_timer['act']['ka'] = int(re.findall(r'keepalive interval is\s(\d+)', ret2, re.M)[0])
    nbr_timer['act']['ht'] = int(re.findall(r'hold time is\s(\d+)', ret2, re.M)[0])
    logging.info("VR nbr_timer: %s" % nbr_timer)
    return nbr_timer
