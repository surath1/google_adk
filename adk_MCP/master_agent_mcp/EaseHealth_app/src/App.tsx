import React, { useState } from 'react';
import { DollarSign, ArrowUpCircle, ArrowDownCircle, CreditCard, Receipt, Heart, Stethoscope, Pill, Activity, FileText, User } from 'lucide-react';

export default function EaseHealthApp() {
  const [balance, setBalance] = useState(5000);
  const [savingsBalance, setSavingsBalance] = useState(2000);
  const [amount, setAmount] = useState('');
  const [activeTab, setActiveTab] = useState('overview');
  const [transactions, setTransactions] = useState([
    { id: 1, type: 'deposit', amount: 5000, date: '2025-10-01', description: 'Initial HSA Contribution', category: 'contribution' },
    { id: 2, type: 'withdraw', amount: 250, date: '2025-10-15', description: 'Pharmacy - Prescription', category: 'pharmacy' },
    { id: 3, type: 'withdraw', amount: 150, date: '2025-10-20', description: 'Doctor Visit - Checkup', category: 'doctor' }
  ]);
  const [selectedCategory, setSelectedCategory] = useState('contribution');

  const categories = [
    { value: 'contribution', label: 'HSA Contribution', icon: DollarSign },
    { value: 'doctor', label: 'Doctor Visit', icon: Stethoscope },
    { value: 'pharmacy', label: 'Pharmacy', icon: Pill },
    { value: 'hospital', label: 'Hospital', icon: Activity },
    { value: 'insurance', label: 'Insurance', icon: FileText },
    { value: 'other', label: 'Other Medical', icon: Heart }
  ];

  const deposit = () => {
    const value = parseFloat(amount);
    if (value > 0) {
      setBalance(balance + value);
      setTransactions([
        {
          id: Date.now(),
          type: 'deposit',
          amount: value,
          date: new Date().toISOString().split('T')[0],
          description: `${categories.find(c => c.value === selectedCategory)?.label || 'Deposit'}`,
          category: selectedCategory
        },
        ...transactions
      ]);
      setAmount('');
    }
  };

  const withdraw = () => {
    const value = parseFloat(amount);
    if (value > 0 && value <= balance) {
      setBalance(balance - value);
      setTransactions([
        {
          id: Date.now(),
          type: 'withdraw',
          amount: value,
          date: new Date().toISOString().split('T')[0],
          description: `${categories.find(c => c.value === selectedCategory)?.label || 'Withdrawal'}`,
          category: selectedCategory
        },
        ...transactions
      ]);
      setAmount('');
    } else if (value > balance) {
      alert('Insufficient HSA funds!');
    }
  };

  const transferToSavings = () => {
    const value = parseFloat(amount);
    if (value > 0 && value <= balance) {
      setBalance(balance - value);
      setSavingsBalance(savingsBalance + value);
      setTransactions([
        {
          id: Date.now(),
          type: 'transfer',
          amount: value,
          date: new Date().toISOString().split('T')[0],
          description: 'Transfer to Health Savings',
          category: 'contribution'
        },
        ...transactions
      ]);
      setAmount('');
    }
  };

  const getTotalByCategory = (category: string) => {
    return transactions
      .filter(t => t.category === category && t.type === 'withdraw')
      .reduce((sum, t) => sum + t.amount, 0);
  };

  const getCategoryIcon = (category: string) => {
    const cat = categories.find(c => c.value === category);
    return cat ? cat.icon : Heart;
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-teal-50 via-blue-50 to-indigo-100 p-8">
      <div className="max-w-6xl mx-auto">
        <div className="flex items-center gap-3 mb-8">
          <Heart className="text-teal-600" size={48} />
          <div>
            <h1 className="text-4xl font-bold text-gray-800">EaseHealth</h1>
            <p className="text-gray-600">Health Savings & Medical Expense Management</p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-gray-600 text-sm">HSA Balance</p>
              <CreditCard className="text-teal-600" size={24} />
            </div>
            <h2 className="text-3xl font-bold text-gray-800">${balance.toFixed(2)}</h2>
            <p className="text-xs text-gray-500 mt-1">Health Spending Account</p>
          </div>

          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-gray-600 text-sm">Health Savings</p>
              <Heart className="text-pink-600" size={24} />
            </div>
            <h2 className="text-3xl font-bold text-gray-800">${savingsBalance.toFixed(2)}</h2>
            <p className="text-xs text-gray-500 mt-1">Emergency Medical Fund</p>
          </div>

          <div className="bg-white rounded-lg shadow-lg p-6">
            <div className="flex items-center justify-between mb-2">
              <p className="text-gray-600 text-sm">Total Assets</p>
              <Activity className="text-blue-600" size={24} />
            </div>
            <h2 className="text-3xl font-bold text-gray-800">${(balance + savingsBalance).toFixed(2)}</h2>
            <p className="text-xs text-gray-500 mt-1">Combined Healthcare Funds</p>
          </div>
        </div>

        <div className="flex gap-2 mb-6 overflow-x-auto pb-2">
          <button
            onClick={() => setActiveTab('overview')}
            className={`px-6 py-3 rounded-lg font-semibold transition ${
              activeTab === 'overview'
                ? 'bg-teal-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => setActiveTab('transactions')}
            className={`px-6 py-3 rounded-lg font-semibold transition ${
              activeTab === 'transactions'
                ? 'bg-teal-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            Transactions
          </button>
          <button
            onClick={() => setActiveTab('expenses')}
            className={`px-6 py-3 rounded-lg font-semibold transition ${
              activeTab === 'expenses'
                ? 'bg-teal-600 text-white'
                : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            Expense Analysis
          </button>
        </div>

        {activeTab === 'overview' && (
          <div className="bg-white rounded-lg shadow-lg p-8">
            <h3 className="text-2xl font-bold text-gray-800 mb-6">Account Management</h3>
            
            <div className="mb-6">
              <label className="block text-gray-700 font-semibold mb-2">
                Select Category
              </label>
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-teal-500 transition mb-4"
              >
                {categories.map(cat => (
                  <option key={cat.value} value={cat.value}>
                    {cat.label}
                  </option>
                ))}
              </select>

              <label className="block text-gray-700 font-semibold mb-2">
                Enter Amount
              </label>
              <input
                type="number"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                placeholder="0.00"
                className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-teal-500 transition mb-4 text-lg"
              />
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <button
                  onClick={deposit}
                  className="bg-green-600 text-white px-6 py-4 rounded-lg hover:bg-green-700 transition flex items-center justify-center gap-2 font-semibold"
                >
                  <ArrowDownCircle size={24} />
                  Add Funds
                </button>
                <button
                  onClick={withdraw}
                  className="bg-red-600 text-white px-6 py-4 rounded-lg hover:bg-red-700 transition flex items-center justify-center gap-2 font-semibold"
                >
                  <ArrowUpCircle size={24} />
                  Pay Expense
                </button>
                <button
                  onClick={transferToSavings}
                  className="bg-blue-600 text-white px-6 py-4 rounded-lg hover:bg-blue-700 transition flex items-center justify-center gap-2 font-semibold"
                >
                  <Heart size={24} />
                  Save
                </button>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'transactions' && (
          <div className="bg-white rounded-lg shadow-lg p-8">
            <div className="flex items-center gap-2 mb-6">
              <Receipt className="text-teal-600" size={28} />
              <h3 className="text-2xl font-bold text-gray-800">Transaction History</h3>
            </div>

            <div className="space-y-3">
              {transactions.length === 0 ? (
                <p className="text-center text-gray-400 py-8">
                  No transactions yet
                </p>
              ) : (
                transactions.map(transaction => {
                  const IconComponent = getCategoryIcon(transaction.category);
                  return (
                    <div
                      key={transaction.id}
                      className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition"
                    >
                      <div className="flex items-center gap-3">
                        <div className={`p-2 rounded-full ${
                          transaction.type === 'deposit' ? 'bg-green-100' :
                          transaction.type === 'transfer' ? 'bg-blue-100' : 'bg-red-100'
                        }`}>
                          <IconComponent className={
                            transaction.type === 'deposit' ? 'text-green-600' :
                            transaction.type === 'transfer' ? 'text-blue-600' : 'text-red-600'
                          } size={24} />
                        </div>
                        <div>
                          <p className="font-semibold text-gray-800">
                            {transaction.description}
                          </p>
                          <p className="text-sm text-gray-500">{transaction.date}</p>
                        </div>
                      </div>
                      <p
                        className={`text-xl font-bold ${
                          transaction.type === 'deposit' ? 'text-green-600' :
                          transaction.type === 'transfer' ? 'text-blue-600' : 'text-red-600'
                        }`}
                      >
                        {transaction.type === 'deposit' ? '+' : '-'}$
                        {transaction.amount.toFixed(2)}
                      </p>
                    </div>
                  );
                })
              )}
            </div>
          </div>
        )}

        {activeTab === 'expenses' && (
          <div className="bg-white rounded-lg shadow-lg p-8">
            <h3 className="text-2xl font-bold text-gray-800 mb-6">Medical Expense Breakdown</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {categories.filter(c => c.value !== 'contribution').map(category => {
                const total = getTotalByCategory(category.value);
                const IconComponent = category.icon;
                return (
                  <div key={category.value} className="p-4 bg-gray-50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <IconComponent className="text-teal-600" size={24} />
                        <span className="font-semibold text-gray-800">{category.label}</span>
                      </div>
                      <span className="text-lg font-bold text-gray-800">
                        ${total.toFixed(2)}
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-teal-600 h-2 rounded-full transition-all"
                        style={{
                          width: `${Math.min((total / balance) * 100, 100)}%`
                        }}
                      ></div>
                    </div>
                  </div>
                );
              })}
            </div>

            <div className="mt-6 p-4 bg-teal-50 rounded-lg">
              <p className="text-sm text-gray-700">
                <strong>Total Medical Expenses:</strong> $
                {transactions
                  .filter(t => t.type === 'withdraw')
                  .reduce((sum, t) => sum + t.amount, 0)
                  .toFixed(2)}
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

