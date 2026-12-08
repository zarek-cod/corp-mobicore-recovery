/* Ghidra pseudocode. Source artifact: MobiCoreDesktop.exe */

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_141a47f20(longlong param_1,undefined8 param_2)

{
  int iVar1;
  code *pcVar2;
  char cVar3;
  undefined8 uVar4;
  longlong lVar5;
  ulonglong uVar6;
  undefined8 *puVar7;
  undefined8 uVar8;
  undefined8 uVar9;
  undefined1 *puVar10;
  ulonglong uVar11;
  longlong *plVar12;
  undefined1 auStack_1d8 [32];
  undefined1 *puStack_1b8;
  undefined1 *puStack_1b0;
  undefined8 uStack_1a8;
  undefined1 *puStack_1a0;
  int *piStack_198;
  undefined *puStack_190;
  undefined8 uStack_188;
  undefined1 auStack_180 [8];
  undefined1 auStack_178 [24];
  undefined1 auStack_160 [24];
  undefined1 auStack_148 [24];
  undefined1 auStack_130 [24];
  undefined1 auStack_118 [24];
  undefined1 *puStack_100;
  undefined8 *puStack_f8;
  undefined1 auStack_f0 [24];
  undefined1 auStack_d8 [24];
  undefined1 auStack_c0 [56];
  undefined8 *puStack_88;
  longlong alStack_80 [2];
  ulonglong uStack_70;
  ulonglong uStack_68;
  longlong lStack_60;
  longlong lStack_58;
  longlong lStack_50;
  ulonglong uStack_48;
  ulonglong uStack_40;
  ulonglong uStack_38;
  
  uStack_38 = _DAT_142749e80 ^ (ulonglong)auStack_1d8;
  if (*(char *)(param_1 + 0x18) == '\0') {
    uVar4 = _trimmed_QString__QEGBA_AV1_XZ(param_2,auStack_178);
    _toUpper_QString__QEHAA_AV1_XZ(uVar4,auStack_148);
    __1QString__QEAA_XZ(auStack_178);
    uVar4 = FUN_140357820();
    FUN_140394a70(uVar4,alStack_80);
    cVar3 = _isEmpty_QString__QEBA_NXZ(auStack_148);
    if ((((cVar3 == '\0') && (lVar5 = _size_QString__QEBA_JXZ(auStack_148), lVar5 < 0x81)) &&
        (*(char *)(param_1 + 0x470) != '\0')) && (uStack_70 != 0)) {
      *(undefined1 *)(param_1 + 0x18) = 1;
      FUN_141946030(param_1);
      puStack_100 = auStack_c0;
      lStack_60 = param_1;
      lStack_58 = 0;
      lStack_50 = 0;
      uStack_48 = 0;
      uStack_40 = 0;
      plVar12 = alStack_80;
      if (0xf < uStack_68) {
        plVar12 = (longlong *)CONCAT71(alStack_80[0]._1_7_,(undefined1)alStack_80[0]);
      }
      if (0x7fffffffffffffff < uStack_70) {
        FUN_141938310();
        pcVar2 = (code *)swi(3);
        (*pcVar2)();
        return;
      }
      if (uStack_70 < 0x10) {
        uStack_48 = uStack_70;
        uStack_40 = 0xf;
        lStack_58 = *plVar12;
        lStack_50 = plVar12[1];
      }
      else {
        uVar6 = uStack_70 | 0xf;
        uVar11 = 0x7fffffffffffffff;
        if ((uVar6 < 0x8000000000000000) && (uVar11 = uVar6, uVar6 < 0x16)) {
          uVar11 = 0x16;
        }
        lStack_58 = FUN_141932ab0(uVar11 + 1);
        uStack_48 = uStack_70;
        uStack_40 = uVar11;
        FUN_141ff5b70(lStack_58,plVar12,uStack_70 + 1);
      }
      puStack_88 = (undefined8 *)0x0;
      puVar7 = (undefined8 *)FUN_141ff4b6c(0x30);
      *puVar7 = &UNK_1420b8350;
      puVar7[1] = param_1;
      puStack_f8 = puVar7;
      FUN_1419685a0(puVar7 + 2,&lStack_58);
      puStack_88 = puVar7;
      uVar4 = _fromStdString_QByteArray__SA_AV1_AEBV__basic_string_DU__char_traits_D_std__V__allocator_D_2__std___Z
                        (auStack_130,alStack_80);
      piStack_198 = (int *)0x0;
      puStack_190 = &UNK_1420b7310;
      uStack_188 = 0x17;
      uVar8 = __0QString__QEAA___QEAU__QArrayDataPointer__S___Z(auStack_118,&piStack_198);
      uVar9 = FUN_141a309c0(auStack_178);
      uVar8 = _append_QString__QEAAAEAV1_AEBV1__Z(uVar9,uVar8);
      __0QString__QEAA___QEAV0__Z(auStack_160,uVar8);
      uVar8 = __0QUrl__QEAA_AEBVQString__W4ParsingMode_0__Z(auStack_180,auStack_160,0);
      puStack_1b0 = (undefined1 *)CONCAT44(puStack_1b0._4_4_,0xdac);
      puStack_1b8 = auStack_c0;
      FUN_141a49b30(param_1,uVar8,auStack_148,uVar4);
      __1QUrl__QEAA_XZ(auStack_180);
      __1QString__QEAA_XZ(auStack_160);
      __1QString__QEAA_XZ(auStack_178);
      __1QString__QEAA_XZ(auStack_118);
      if (piStack_198 != (int *)0x0) {
        LOCK();
        iVar1 = *piStack_198;
        *piStack_198 = *piStack_198 + -1;
        UNLOCK();
        if (iVar1 == 1) {
          free(piStack_198);
        }
      }
      __1QByteArray__QEAA_XZ(auStack_130);
      if (0xf < uStack_40) {
        if ((0xfff < uStack_40 + 1) && (0x1f < (lStack_58 - *(longlong *)(lStack_58 + -8)) - 8U)) {
          puStack_1b8 = (undefined1 *)0x0;
          _invoke_watson(0,0,0,0);
          pcVar2 = (code *)swi(3);
          (*pcVar2)();
          return;
        }
        func_0x000141ff4bb0();
      }
    }
    else {
      __0QString__QEAA_PEBD_Z(auStack_178,&UNK_14209d840);
      uVar4 = __0QString__QEAA_XZ(&lStack_60);
      __0QString__QEAA_PEBD_Z(auStack_118,&UNK_142085e08);
      puVar10 = (undefined1 *)__0QString__QEAA_XZ(auStack_d8);
      piStack_198 = (int *)0x0;
      puStack_190 = &UNK_1420b72f0;
      uStack_188 = 0xe;
      uVar8 = __0QString__QEAA___QEAU__QArrayDataPointer__S___Z(auStack_f0,&piStack_198);
      __0QString__QEAA_PEBD_Z(auStack_130,&UNK_14207eee0);
      __0QString__QEAA_PEBD_Z(auStack_160,&UNK_1420ad4e8);
      puStack_1a0 = auStack_178;
      puStack_1b0 = auStack_118;
      puStack_1b8 = puVar10;
      uStack_1a8 = uVar4;
      FUN_141a49600(param_1,auStack_160,auStack_130,uVar8);
      __1QString__QEAA_XZ(auStack_160);
      __1QString__QEAA_XZ(auStack_130);
      __1QString__QEAA_XZ(auStack_f0);
      if (piStack_198 != (int *)0x0) {
        LOCK();
        iVar1 = *piStack_198;
        *piStack_198 = *piStack_198 + -1;
        UNLOCK();
        if (iVar1 == 1) {
          free(piStack_198);
        }
      }
      __1QString__QEAA_XZ(auStack_d8);
      __1QString__QEAA_XZ(auStack_118);
      __1QString__QEAA_XZ(&lStack_60);
      __1QString__QEAA_XZ(auStack_178);
    }
    if (0xf < uStack_68) {
      if ((0xfff < uStack_68 + 1) &&
         (0x1f < (CONCAT71(alStack_80[0]._1_7_,(undefined1)alStack_80[0]) -
                 *(longlong *)(CONCAT71(alStack_80[0]._1_7_,(undefined1)alStack_80[0]) + -8)) - 8U))
      {
        puStack_1b8 = (undefined1 *)0x0;
        _invoke_watson(0,0,0,0);
        pcVar2 = (code *)swi(3);
        (*pcVar2)();
        return;
      }
      func_0x000141ff4bb0();
    }
    uStack_70 = 0;
    uStack_68 = 0xf;
    alStack_80[0]._0_1_ = 0;
    __1QString__QEAA_XZ(auStack_148);
  }
  FUN_141ff50c0(uStack_38 ^ (ulonglong)auStack_1d8);
  return;
}

