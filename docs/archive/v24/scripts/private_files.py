"""Restrict installer backup files before writing configuration bytes."""
import os
import stat


def secure_file(path, fd):
    if os.name != "nt":
        os.fchmod(fd, 0o600)
        info = os.fstat(fd)
        if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
            raise OSError("Cannot establish private backup permissions")
        return

    import ctypes as c
    from ctypes import wintypes as w

    adv = c.WinDLL("advapi32", use_last_error=True)
    kernel = c.WinDLL("kernel32", use_last_error=True)
    def bind(lib, name, args, result=w.BOOL):
        fn = getattr(lib, name)
        fn.argtypes, fn.restype = args, result
        return fn
    def check(ok):
        if not ok:
            raise OSError(c.get_last_error(), "Cannot establish private backup permissions")
    process = bind(kernel, "GetCurrentProcess", [], w.HANDLE)
    close = bind(kernel, "CloseHandle", [w.HANDLE])
    free = bind(kernel, "LocalFree", [c.c_void_p], c.c_void_p)
    token_open = bind(adv, "OpenProcessToken", [w.HANDLE, w.DWORD, c.POINTER(w.HANDLE)])
    token_info = bind(adv, "GetTokenInformation", [w.HANDLE, c.c_int, c.c_void_p, w.DWORD, c.POINTER(w.DWORD)])
    sid_string = bind(adv, "ConvertSidToStringSidW", [c.c_void_p, c.POINTER(w.LPWSTR)])
    descriptor = bind(adv, "ConvertStringSecurityDescriptorToSecurityDescriptorW",
                      [w.LPCWSTR, w.DWORD, c.POINTER(c.c_void_p), c.POINTER(w.DWORD)])
    set_security = bind(adv, "SetFileSecurityW", [w.LPCWSTR, w.DWORD, c.c_void_p])
    get_security = bind(adv, "GetFileSecurityW", [w.LPCWSTR, w.DWORD, c.c_void_p, w.DWORD, c.POINTER(w.DWORD)])
    to_string = bind(adv, "ConvertSecurityDescriptorToStringSecurityDescriptorW",
                     [c.c_void_p, w.DWORD, w.DWORD, c.POINTER(w.LPWSTR), c.POINTER(w.DWORD)])
    token = w.HANDLE()
    check(token_open(process(), 0x0008, c.byref(token)))  # TOKEN_QUERY
    try:
        size = w.DWORD()
        token_info(token, 1, None, 0, c.byref(size))  # TokenUser
        if not size.value:
            check(False)
        buf = c.create_string_buffer(size.value)
        check(token_info(token, 1, buf, size.value, c.byref(size)))
        sid = c.cast(buf, c.POINTER(c.c_void_p))[0]
        text = w.LPWSTR()
        check(sid_string(sid, c.byref(text)))
        try:
            sid_text = text.value
        finally:
            free(c.cast(text, c.c_void_p))
    finally:
        close(token)

    sd = c.c_void_p()
    check(descriptor("D:P(A;;FA;;;" + sid_text + ")(A;;FA;;;SY)", 1, c.byref(sd), None))
    try:
        # Protected DACL, current user and SYSTEM only.
        check(set_security(str(path), 0x80000004, sd))
        needed = w.DWORD()
        get_security(str(path), 4, None, 0, c.byref(needed))
        if not needed.value:
            check(False)
        actual = c.create_string_buffer(needed.value)
        check(get_security(str(path), 4, actual, needed.value, c.byref(needed)))
        def render(ptr):
            out = w.LPWSTR()
            check(to_string(ptr, 1, 4, c.byref(out), None))
            try:
                return out.value
            finally:
                free(c.cast(out, c.c_void_p))
        if render(sd) != render(actual):
            raise OSError("Backup DACL verification failed")
    finally:
        free(sd)
