/**
 * Pure, deterministic financial & local-unit calculators for the Start-a-Business Pathway.
 * Every input is typed by the learner — zero hardcoded market prices.
 */

export interface ProfitLossResult {
  valid: boolean;
  totalCost: number;
  totalRevenue: number;
  netProfit: number;
  marginPct: number | null;
  status: 'profit' | 'loss' | 'breakeven' | 'invalid';
}

export function calculateProfitLoss(
  unitCost: number,
  quantity: number,
  sellingPrice: number,
  extraCosts = 0,
): ProfitLossResult {
  if (
    !Number.isFinite(unitCost) ||
    !Number.isFinite(quantity) ||
    !Number.isFinite(sellingPrice) ||
    !Number.isFinite(extraCosts) ||
    unitCost < 0 ||
    quantity < 0 ||
    sellingPrice < 0 ||
    extraCosts < 0
  ) {
    return {
      valid: false,
      totalCost: 0,
      totalRevenue: 0,
      netProfit: 0,
      marginPct: null,
      status: 'invalid',
    };
  }

  const totalCost = round2(unitCost * quantity + extraCosts);
  const totalRevenue = round2(sellingPrice * quantity);
  const netProfit = round2(totalRevenue - totalCost);
  const marginPct = totalRevenue > 0 ? round2((netProfit / totalRevenue) * 100) : null;
  const status = netProfit > 0 ? 'profit' : netProfit < 0 ? 'loss' : 'breakeven';

  return { valid: true, totalCost, totalRevenue, netProfit, marginPct, status };
}

export interface BreakEvenResult {
  valid: boolean;
  contributionPerUnit: number;
  breakEvenUnits: number | null;
  breakEvenRevenue: number | null;
  achievable: boolean;
}

export function calculateBreakEven(
  fixedCosts: number,
  variableCostPerUnit: number,
  sellingPricePerUnit: number,
): BreakEvenResult {
  if (
    !Number.isFinite(fixedCosts) ||
    !Number.isFinite(variableCostPerUnit) ||
    !Number.isFinite(sellingPricePerUnit) ||
    fixedCosts < 0 ||
    variableCostPerUnit < 0 ||
    sellingPricePerUnit < 0
  ) {
    return {
      valid: false,
      contributionPerUnit: 0,
      breakEvenUnits: null,
      breakEvenRevenue: null,
      achievable: false,
    };
  }

  const contributionPerUnit = round2(sellingPricePerUnit - variableCostPerUnit);
  if (contributionPerUnit <= 0) {
    return {
      valid: true,
      contributionPerUnit,
      breakEvenUnits: null,
      breakEvenRevenue: null,
      achievable: false,
    };
  }

  const breakEvenUnits = fixedCosts === 0 ? 0 : Math.ceil(fixedCosts / contributionPerUnit);
  const breakEvenRevenue = round2(breakEvenUnits * sellingPricePerUnit);

  return {
    valid: true,
    contributionPerUnit,
    breakEvenUnits,
    breakEvenRevenue,
    achievable: true,
  };
}

export interface MonthlyBudgetResult {
  valid: boolean;
  totalIncome: number;
  totalExpenses: number;
  monthlyNet: number;
  targetSavings: number;
  monthsToGoal: number | null;
}

export function calculateMonthlyBudget(
  monthlyIncome: number,
  essentialsExpense: number,
  otherExpense: number,
  savingsGoal: number,
): MonthlyBudgetResult {
  if (
    !Number.isFinite(monthlyIncome) ||
    !Number.isFinite(essentialsExpense) ||
    !Number.isFinite(otherExpense) ||
    !Number.isFinite(savingsGoal) ||
    monthlyIncome < 0 ||
    essentialsExpense < 0 ||
    otherExpense < 0 ||
    savingsGoal < 0
  ) {
    return {
      valid: false,
      totalIncome: 0,
      totalExpenses: 0,
      monthlyNet: 0,
      targetSavings: 0,
      monthsToGoal: null,
    };
  }

  const totalIncome = round2(monthlyIncome);
  const totalExpenses = round2(essentialsExpense + otherExpense);
  const monthlyNet = round2(totalIncome - totalExpenses);
  const targetSavings = round2(savingsGoal);
  const monthsToGoal =
    targetSavings === 0
      ? 0
      : monthlyNet > 0
      ? Math.ceil(targetSavings / monthlyNet)
      : null;

  return {
    valid: true,
    totalIncome,
    totalExpenses,
    monthlyNet,
    targetSavings,
    monthsToGoal,
  };
}

export type WeightUnit = 'kg' | 'maund' | 'seer';
export type AreaUnit = 'acre' | 'kanal' | 'marla' | 'hectare';

/**
 * Weight conversion factors:
 * - Standard Pakistani agricultural market maund (mun) = 40 kg (PBS / MNFSR convention).
 * - Traditional seer ≈ 0.9331 kg (often rounded to 1 kg in informal markets — flagged "verify locally").
 */
export const WEIGHT_TO_KG: Record<WeightUnit, { factor: number; citation: string; verifyLocally: boolean }> = {
  kg: { factor: 1, citation: 'SI Kilogram (exact)', verifyLocally: false },
  maund: {
    factor: 40,
    citation: 'Pakistan standard agricultural maund = 40 kg (MNFSR / PBS convention)',
    verifyLocally: false,
  },
  seer: {
    factor: 0.9331,
    citation: 'Traditional seer (~0.9331 kg; some markets use 1 kg — verify locally)',
    verifyLocally: true,
  },
};

/**
 * Land area conversion factors:
 * - 1 acre = 8 kanals = 160 marlas (standard Pakistani revenue/land measurement; marla sq-ft varies by city — verify locally for urban plots).
 * - 1 hectare = 2.47105 acres (exact metric conversion used in MNFSR CAP pipeline).
 */
export const AREA_TO_ACRE: Record<AreaUnit, { factor: number; citation: string; verifyLocally: boolean }> = {
  acre: { factor: 1, citation: 'Standard Acre = 8 kanals = 160 marlas', verifyLocally: false },
  kanal: { factor: 1 / 8, citation: '8 kanals = 1 acre (verify locally for urban marla size)', verifyLocally: true },
  marla: { factor: 1 / 160, citation: '20 marlas = 1 kanal; 160 marlas = 1 acre (verify locally)', verifyLocally: true },
  hectare: { factor: 2.47105, citation: 'SI Metric: 1 hectare = 2.47105 acres (MNFSR CAP)', verifyLocally: false },
};

export function convertWeight(value: number, from: WeightUnit, to: WeightUnit): number | null {
  if (!Number.isFinite(value) || value < 0) return null;
  const kg = value * WEIGHT_TO_KG[from].factor;
  return round4(kg / WEIGHT_TO_KG[to].factor);
}

export function convertArea(value: number, from: AreaUnit, to: AreaUnit): number | null {
  if (!Number.isFinite(value) || value < 0) return null;
  const acres = value * AREA_TO_ACRE[from].factor;
  return round4(acres / AREA_TO_ACRE[to].factor);
}

function round2(n: number): number {
  return Math.round(n * 100) / 100;
}

function round4(n: number): number {
  return Math.round(n * 10000) / 10000;
}
