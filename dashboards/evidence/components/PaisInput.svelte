<script>
	// Selector de país con mini-banderas (ES-PT / ES / PT), visualmente idéntico al
	// <ButtonGroup> nativo de Evidence, que solo admite texto plano en las etiquetas
	// (por eso existe este componente). Escribe en el store de inputs igual que
	// ButtonGroup, así que las queries lo leen como '${inputs.pais}' (ALL/ES/PT).
	// Las clases se copian literalmente de ButtonGroup/ButtonGroupItem: Tailwind no
	// escanea components/, de modo que solo se pueden usar clases ya compiladas.
	import { getInputContext } from '@evidence-dev/sdk/utils/svelte';
	import es from './flags/es.png';
	import pt from './flags/pt.png';

	/** nombre del input que consumen las queries */
	export let name = 'pais';
	export let title = 'País';

	const opciones = [
		{ value: 'ALL', alt: 'ES-PT', tip: 'Ambos (España y Portugal)', banderas: [es, pt] },
		{ value: 'ES', alt: 'ES', tip: 'España', banderas: [es] },
		{ value: 'PT', alt: 'PT', tip: 'Portugal', banderas: [pt] }
	];

	const inputs = getInputContext();
	let sel = 'ALL';
	$inputs[name] = sel;

	const pick = (v) => {
		sel = v;
		$inputs[name] = v;
	};
</script>

<div
	class="inline-block overflow-scroll no-scrollbar align-bottom w-fit max-w-full flex-col mt-0.5 mb-3 ml-0 mr-2"
>
	<span class="text-xs font-medium text-base-content block mb-0.5">{title}</span>
	<div
		class="inline-flex rounded-md shadow-sm overflow-auto border border-base-300 no-scrollbar h-8 mb-1"
		role="group"
	>
		{#each opciones as o}
			<button
				type="button"
				title={o.tip}
				aria-pressed={sel === o.value}
				class="flex-none py-1 font-medium px-3 text-xs truncate
				border-r last:border-none border-base-300
				hover:bg-base-200 focus:z-10 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-base-300
				{sel === o.value ? 'z-10 bg-base-200 text-primary' : 'z-0 bg-base-100'}"
				on:click={() => pick(o.value)}
			>
				{#each o.banderas as b, i}
					<img
						src={b}
						alt={o.alt}
						style="display:inline-block;height:12px;width:auto;vertical-align:middle;{i
							? 'margin-left:3px;'
							: ''}"
					/>
				{/each}
			</button>
		{/each}
	</div>
</div>
