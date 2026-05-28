export default function Header() {
  return (
    <header className="bg-gradient-to-br from-afriai to-afriai-light text-white py-10 px-6 text-center rounded-b-3xl shadow-lg">
      <div className="flex items-center justify-center gap-4">
        <img
          src="/logo.png"
          alt="AfriAI Solutions"
          className="h-16 w-16 rounded-full bg-white p-1"
        />
        <h1 className="text-4xl font-bold">AfriAI Recruitment Agent</h1>
      </div>
      <p className="mt-3 italic text-indigo-100">"Transform data into solutions"</p>
      <p className="mt-1 text-sm text-indigo-200">
        Multi-agents IA · CrewAI + Mistral · Tri automatisé de candidatures
      </p>
    </header>
  );
}
